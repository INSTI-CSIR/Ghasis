#!/usr/bin/env python3
"""
ISO 28258 ETL Frontend - Streamlit UI for bulk data import.

A user-friendly interface for importing soil data into ISO 28258 databases.
"""

import copy
import csv
import io
import json
import logging
import os
import sys
import tempfile
import threading
import time
from contextlib import contextmanager

import pandas as pd
import streamlit as st


def get_csv_headers(uploaded_file):
    """Read only the header row from a CSV file."""
    if uploaded_file is None:
        return []

    # Save current position
    pos = uploaded_file.tell()
    uploaded_file.seek(0)

    # Read first line to get headers
    content = uploaded_file.read().decode('utf-8')
    uploaded_file.seek(pos)  # Restore position

    reader = csv.reader(io.StringIO(content))
    try:
        headers = next(reader)
        return [h.strip() for h in headers]
    except StopIteration:
        return []


def extract_columns_from_results(results_config):
    """
    Extract column names from a results config that can be either:
    - Array format: [{"column_name": "col1", ...}, {"column_name": "col2", ...}]
    - Dictionary format: {"col1": {...}, "col2": {...}} (key is the column name)

    Returns:
        Set of column names
    """
    columns = set()

    if isinstance(results_config, list):
        # Array format: [{"column_name": "col1", ...}, {"column_name": "col2", ...}]
        for item in results_config:
            if isinstance(item, dict):
                col = item.get("column_name", "")
                if col:
                    columns.add(col)
    elif isinstance(results_config, dict):
        # Dictionary format: {"col1": {...}, "col2": {...}} - keys are column names
        for key in results_config.keys():
            columns.add(key)

    return columns


def get_required_columns_from_config(config_dict, file_type):
    """
    Extract required column names from config for a specific file type.

    Args:
        config_dict: Parsed config JSON
        file_type: 'field' for field data CSV,
                   'specimen_chemistry' for soil chemistry CSV (phys_chem_results only),
                   'specimen_spectral' for spectral CSV (spectra_derived_results only)

    Returns:
        Set of required column names (excluding empty ones)
    """
    columns = set()
    mapping = config_dict.get("project", {}).get("mapping_rules", {})

    if file_type == "field":
        # Site position columns
        site = mapping.get("site", {})
        site_pos = site.get("position", {})
        for field in ["latitude", "longitude", "altitude"]:
            col = site_pos.get(field, {}).get("column_name", "")
            if col:
                columns.add(col)

        # Plot columns
        plot = mapping.get("plot", {})
        for field in ["time_stamp", "altitude", "plot_code", "positional_accuracy", "slope_up", "slope_down", "plot_individual"]:
            col = plot.get(field, {}).get("column_name", "")
            if col:
                columns.add(col)

        # Plot position
        plot_pos = plot.get("position", {})
        for field in ["latitude", "longitude"]:
            col = plot_pos.get(field, {}).get("column_name", "")
            if col:
                columns.add(col)

        # Plot results (can be arrays or dictionaries)
        for result_type in ["text_results", "descriptive_results", "numeric_results"]:
            results_config = plot.get(result_type, [])
            columns.update(extract_columns_from_results(results_config))

    elif file_type in ("specimen_chemistry", "specimen_spectral"):
        # Specimen columns - only validate the sample_id column (join key)
        specimen = mapping.get("specimen", {})

        # Only require the sample_id column for joining
        col = specimen.get("sample_id_column", {}).get("column_name", "")
        if col:
            columns.add(col)

        # Validate result columns based on file type
        if file_type == "specimen_chemistry":
            # Only phys_chem_results for chemistry file
            for result_type in ["phys_chem_results"]:
                results_config = specimen.get(result_type, [])
                columns.update(extract_columns_from_results(results_config))
        elif file_type == "specimen_spectral":
            # Only spectra_derived_results for spectral file
            for result_type in ["spectra_derived_results"]:
                results_config = specimen.get(result_type, [])
                columns.update(extract_columns_from_results(results_config))

    return columns


def validate_csv_against_config(config_dict, csv_headers, file_type):
    """
    Validate that all required config columns exist in CSV headers.

    Comparison is case-insensitive since the ETL handles column names
    case-insensitively. Users shouldn't have to worry about case.

    Returns:
        tuple: (is_valid, missing_columns)
    """
    required = get_required_columns_from_config(config_dict, file_type)

    # Case-insensitive comparison - convert CSV headers to lowercase for lookup
    csv_headers_lower = {h.lower() for h in csv_headers}

    # Find missing columns (case-insensitive)
    missing = {col for col in required if col.lower() not in csv_headers_lower}

    return len(missing) == 0, missing


def render_scalar_field(label, field_dict, key_prefix, csv_headers=None):
    """Render a scalar config field (column_name + optional default_value).

    Returns the mutated field_dict.
    """
    help_text = field_dict.get("note") or field_dict.get("notes") or None

    if csv_headers:
        # Build options: empty string + sorted CSV headers
        options = [""] + sorted(csv_headers)
        current = field_dict.get("column_name", "")
        # Find current value in options (case-insensitive)
        selected_index = 0
        for i, opt in enumerate(options):
            if opt.lower() == current.lower() and opt != "":
                selected_index = i
                break

        field_dict["column_name"] = st.selectbox(
            label,
            options=options,
            index=selected_index,
            help=help_text,
            key=key_prefix,
        )
    else:
        field_dict["column_name"] = st.text_input(
            label,
            value=field_dict.get("column_name", ""),
            help=help_text,
            key=key_prefix,
        )

    # Render default_value if present in the original dict
    if "default_value" in field_dict:
        field_dict["default_value"] = st.text_input(
            f"{label} - default value",
            value=field_dict.get("default_value", ""),
            help="Used when column is empty or not specified",
            key=f"{key_prefix}_default",
        )

    return field_dict


def render_results_array(label, results_list, key_prefix, csv_headers=None):
    """Render a result array (phys_chem_results, descriptive_results, etc.)
    using st.data_editor.

    Returns list of dicts.
    """
    # Filter out empty placeholder rows for display
    display_list = [
        row for row in results_list
        if isinstance(row, dict) and row.get("column_name", "").strip()
    ]

    if not display_list:
        # Determine column schema from original list or use a sensible default
        if results_list and isinstance(results_list[0], dict):
            columns = list(results_list[0].keys())
        else:
            columns = ["column_name", "db_property_uri"]
        display_list = [{col: "" for col in columns}]
        # Show as empty dataframe with correct columns
        df = pd.DataFrame(display_list).iloc[0:0]
    else:
        df = pd.DataFrame(display_list)

    # Configure column_name as selectbox if CSV headers available
    column_config = {}
    if csv_headers and "column_name" in df.columns:
        column_config["column_name"] = st.column_config.SelectboxColumn(
            "column_name",
            options=sorted(csv_headers),
        )

    st.markdown(f"**{label}**")
    edited_df = st.data_editor(
        df,
        key=f"{key_prefix}_editor",
        num_rows="dynamic",
        width="stretch",
        column_config=column_config,
    )

    # Convert back to list of dicts, filter out fully empty rows
    result = []
    for _, row in edited_df.iterrows():
        row_dict = row.to_dict()
        # Replace NaN with empty string
        row_dict = {k: ("" if pd.isna(v) else v) for k, v in row_dict.items()}
        if any(str(v).strip() for v in row_dict.values()):
            result.append(row_dict)

    # If empty, keep at least one placeholder row with correct keys
    if not result and results_list and isinstance(results_list[0], dict):
        result = [{k: "" for k in results_list[0].keys()}]

    return result


def load_config_schema():
    """Load config_schema.json from the etl or parent directory.

    Returns the parsed schema dict, or None if not found.
    """
    etl_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates = [
        os.path.join(etl_dir, "config_schema.json"),
        os.path.join(os.path.dirname(etl_dir), "config_schema.json"),
    ]
    for path in candidates:
        try:
            with open(path, 'r') as f:
                return json.load(f)
        except Exception:
            continue
    return None


def _resolve_ref(schema_root, ref_or_node):
    """Resolve a $ref pointer (e.g. '#/$defs/column_field') against the schema root.

    If the node contains a $ref, the referenced definition is merged with any
    sibling keys (title, description overrides). Otherwise returns the node as-is.
    """
    if not isinstance(ref_or_node, dict):
        return ref_or_node
    ref = ref_or_node.get("$ref")
    if not ref:
        return ref_or_node
    # Navigate the $ref path (e.g. "#/$defs/column_field")
    parts = ref.lstrip("#/").split("/")
    resolved = schema_root
    for part in parts:
        resolved = resolved.get(part, {})
    # Merge: resolved base + overrides from the referencing node
    merged = dict(resolved)
    for k, v in ref_or_node.items():
        if k != "$ref":
            merged[k] = v
    return merged


def _is_column_field(schema_node, schema_root):
    """Check if a schema node represents a simple column_name field."""
    resolved = _resolve_ref(schema_root, schema_node)
    props = resolved.get("properties", {})
    return "column_name" in props and resolved.get("type") == "object"


def _is_laboratory_field(schema_node, schema_root):
    """Check if a schema node represents a laboratory field (has default_value)."""
    resolved = _resolve_ref(schema_root, schema_node)
    props = resolved.get("properties", {})
    return "column_name" in props and "default_value" in props


def _is_result_array(schema_node, schema_root):
    """Check if a schema node represents a results array."""
    resolved = _resolve_ref(schema_root, schema_node)
    return resolved.get("type") == "array" and "items" in resolved


def _is_nested_object(schema_node, schema_root):
    """Check if a schema node is a nested object with its own properties."""
    resolved = _resolve_ref(schema_root, schema_node)
    return resolved.get("type") == "object" and "properties" in resolved


def _get_headers_for_section(section_key, available_headers):
    """Return the appropriate CSV headers for a given config section."""
    if section_key == "specimen":
        return available_headers.get("specimen")
    return available_headers.get("field")


def render_section(schema_node, config_node, key_prefix, csv_headers, schema_root):
    """Recursively render config fields driven by a schema node.

    Walks the schema properties and dispatches to the appropriate renderer
    based on the property type (column field, result array, nested object).
    """
    resolved = _resolve_ref(schema_root, schema_node)
    props = resolved.get("properties", {})

    # Separate property types for layout
    scalar_fields = []
    nested_objects = []
    result_arrays = []

    for prop_key, prop_schema in props.items():
        prop_resolved = _resolve_ref(schema_root, prop_schema)
        if _is_result_array(prop_schema, schema_root):
            result_arrays.append((prop_key, prop_schema, prop_resolved))
        elif _is_column_field(prop_schema, schema_root) or _is_laboratory_field(prop_schema, schema_root):
            scalar_fields.append((prop_key, prop_schema, prop_resolved))
        elif _is_nested_object(prop_schema, schema_root):
            nested_objects.append((prop_key, prop_schema, prop_resolved))

    # Render scalar fields in columns (up to 3 per row)
    if scalar_fields:
        st.markdown("**Core fields**")
        cols_per_row = min(3, len(scalar_fields))
        for i in range(0, len(scalar_fields), cols_per_row):
            batch = scalar_fields[i:i + cols_per_row]
            cols = st.columns(len(batch))
            for col, (prop_key, prop_schema, prop_resolved) in zip(cols, batch):
                with col:
                    label = prop_resolved.get("title", prop_key)
                    if prop_key not in config_node:
                        config_node[prop_key] = {}
                    render_scalar_field(
                        label,
                        config_node[prop_key],
                        f"{key_prefix}_{prop_key}",
                        csv_headers,
                    )

    # Render nested objects (position, organization)
    for prop_key, prop_schema, prop_resolved in nested_objects:
        title = prop_resolved.get("title", prop_key)
        st.markdown(f"**{title}**")
        if prop_key not in config_node:
            config_node[prop_key] = {}
        render_section(
            prop_schema,
            config_node[prop_key],
            f"{key_prefix}_{prop_key}",
            csv_headers,
            schema_root,
        )

    # Render result arrays
    if result_arrays:
        st.divider()
        for prop_key, prop_schema, prop_resolved in result_arrays:
            title = prop_resolved.get("title", prop_key)
            if prop_key not in config_node:
                config_node[prop_key] = []
            config_node[prop_key] = render_results_array(
                title,
                config_node[prop_key],
                f"{key_prefix}_{prop_key}",
                csv_headers,
            )


def render_config_editor(config_dict, available_headers=None, schema=None):
    """Render the full config editor UI, driven by config_schema.json.

    Args:
        config_dict: The config dict (will be deep-copied internally).
        available_headers: Dict with keys 'field', 'specimen', 'spectral'
                          mapping to lists of CSV header strings.
        schema: The parsed config_schema.json dict. If None, falls back
                to a basic project name/description editor only.

    Returns:
        The edited config dict.
    """
    if available_headers is None:
        available_headers = {}

    config = copy.deepcopy(config_dict)

    if not schema:
        # Minimal fallback: just project name and description
        col1, col2 = st.columns(2)
        with col1:
            config.setdefault("project", {})["name"] = st.text_input(
                "Project name",
                value=config.get("project", {}).get("name", ""),
                key="cfg_proj_name",
            )
        with col2:
            config.setdefault("project", {})["description"] = st.text_input(
                "Project description",
                value=config.get("project", {}).get("description", ""),
                key="cfg_proj_desc",
            )
        errors = validate_config_structure(config, schema)
        if errors:
            for err in errors:
                st.warning(err)
        return config

    schema_root = schema
    project_schema = _resolve_ref(schema_root, schema.get("properties", {}).get("project", {}))
    project_props = project_schema.get("properties", {})

    # -- Project info (name, description) --
    col1, col2 = st.columns(2)
    config.setdefault("project", {})
    with col1:
        config["project"]["name"] = st.text_input(
            project_props.get("name", {}).get("title", "Project name"),
            value=config["project"].get("name", ""),
            key="cfg_proj_name",
        )
    with col2:
        config["project"]["description"] = st.text_input(
            project_props.get("description", {}).get("title", "Project description"),
            value=config["project"].get("description", ""),
            key="cfg_proj_desc",
        )

    # -- Mapping rules sections (site, plot, specimen) --
    mapping_schema = _resolve_ref(schema_root, project_props.get("mapping_rules", {}))
    mapping_props = mapping_schema.get("properties", {})
    mapping = config["project"].setdefault("mapping_rules", {})

    for section_key, section_schema in mapping_props.items():
        section_resolved = _resolve_ref(schema_root, section_schema)
        title = section_resolved.get("title", section_key)
        headers = _get_headers_for_section(section_key, available_headers)

        with st.expander(title, expanded=False):
            mapping.setdefault(section_key, {})
            render_section(
                section_schema,
                mapping[section_key],
                f"cfg_{section_key}",
                headers,
                schema_root,
            )

            # Render extra arrays present in config but not in schema
            # (e.g. spectra_derived_results added by specific adaptations)
            for extra_key, extra_val in list(mapping[section_key].items()):
                if isinstance(extra_val, list) and extra_key not in section_resolved.get("properties", {}):
                    hdrs = available_headers.get("spectral") if "spectral" in extra_key else headers
                    mapping[section_key][extra_key] = render_results_array(
                        extra_key.replace("_", " ").title(),
                        extra_val,
                        f"cfg_{section_key}_{extra_key}",
                        hdrs,
                    )

    # Validate structure
    errors = validate_config_structure(config, schema)
    if errors:
        for err in errors:
            st.warning(err)

    return config


def validate_config_structure(config, schema=None):
    """Validate the edited config against the schema structure.

    Walks the schema's required fields at each level and checks that
    they exist with non-empty column_name where applicable.

    Returns list of error/warning messages (empty = valid).
    """
    errors = []

    if not schema:
        # Minimal validation without schema
        project = config.get("project")
        if not project:
            errors.append("Missing 'project' key")
            return errors
        if not project.get("name", "").strip():
            errors.append("Project name is empty")
        return errors

    schema_root = schema

    def _validate_node(node, schema_node, path):
        """Recursively validate a config node against its schema."""
        resolved = _resolve_ref(schema_root, schema_node)
        if resolved.get("type") != "object":
            return

        required = resolved.get("required", [])
        props = resolved.get("properties", {})

        for req_key in required:
            if req_key not in node or node[req_key] is None:
                title = _resolve_ref(schema_root, props.get(req_key, {})).get("title", req_key)
                errors.append(f"Missing required field: {title} (in {path})")
                continue

            req_schema = props.get(req_key, {})
            req_resolved = _resolve_ref(schema_root, req_schema)

            # If it is a column_field, check column_name is non-empty
            if _is_column_field(req_schema, schema_root):
                col_val = node[req_key].get("column_name", "")
                if not str(col_val).strip():
                    title = req_resolved.get("title", req_key)
                    errors.append(f"{title} column is required for the ETL to work")

        # Recurse into sub-objects
        for prop_key, prop_schema in props.items():
            if prop_key in node and isinstance(node[prop_key], dict):
                prop_resolved = _resolve_ref(schema_root, prop_schema)
                if prop_resolved.get("type") == "object" and "properties" in prop_resolved:
                    _validate_node(node[prop_key], prop_schema, f"{path} > {prop_key}")

    project = config.get("project")
    if not project:
        errors.append("Missing 'project' key")
        return errors

    if not project.get("name", "").strip():
        errors.append("Project name is empty")

    _validate_node(config, schema, "config")

    return errors


# Add parent directory to path to import etl_bulk
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from etl_bulk import process_data_bulk


class StreamlitLogHandler(logging.Handler):
    """Custom logging handler that captures logs for Streamlit display."""

    def __init__(self):
        super().__init__()
        self.logs = []

    def emit(self, record):
        log_entry = self.format(record)
        self.logs.append(log_entry)

    def get_logs(self):
        return "\n".join(self.logs)

    def clear(self):
        self.logs = []


@contextmanager
def capture_logs():
    """Context manager to capture ETL logs."""
    handler = StreamlitLogHandler()
    handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))

    root_logger = logging.getLogger()
    original_level = root_logger.level
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(handler)

    try:
        yield handler
    finally:
        root_logger.removeHandler(handler)
        root_logger.setLevel(original_level)


def save_uploaded_file(uploaded_file) -> str:
    """Save an uploaded file to a temporary location and return the path."""
    if uploaded_file is None:
        return None

    suffix = os.path.splitext(uploaded_file.name)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded_file.getvalue())
        return tmp.name


def stop_server():
    """Stop the Streamlit server."""
    import signal
    os.kill(os.getpid(), signal.SIGTERM)


def main():
    st.set_page_config(
        page_title="ISO 28258 ETL",
        page_icon="🌍",
        layout="centered",
    )

    # Initialize session state for tracking ETL running status and results
    if "etl_running" not in st.session_state:
        st.session_state.etl_running = False
    if "etl_result" not in st.session_state:
        st.session_state.etl_result = None  # Will hold {"success": bool, "logs": str, "error": str}
    if "show_config_editor" not in st.session_state:
        st.session_state.show_config_editor = False
    if "edited_config" not in st.session_state:
        st.session_state.edited_config = None

    # Sidebar with stop button
    with st.sidebar:
        st.header("ETL Interface")
        st.markdown("When you're done:")
        if st.button("Stop ETL Interface", type="secondary", use_container_width=True):
            # Show message and attempt to close (browser may block this)
            st.success("ETL interface stopped. You can close this browser tab.")
            # Inject JavaScript to try closing the window (works in some cases)
            st.components.v1.html(
                """
                <script>
                    setTimeout(function() {
                        window.close();
                    }, 1000);
                </script>
                <p style="color: #666; font-size: 14px;">
                    Closing window... If it doesn't close automatically, please close this tab manually.
                </p>
                """,
                height=50,
            )
            time.sleep(1.5)
            stop_server()
        st.divider()
        st.caption("You can also close the terminal window or press Ctrl+C.")

    st.title("ISO 28258 ETL")
    st.markdown("Import soil data into ISO 28258 databases.")

    # Database Connection Section
    st.header("Database Connection")

    col1, col2 = st.columns(2)
    with col1:
        host = st.text_input("Host", value="", help="Database server address")
        user = st.text_input("Username", value="", help="Database username")
        dbname = st.text_input("Database", value="", help="Database name")

    with col2:
        port = st.text_input("Port", value="5432", help="Database port")
        password = st.text_input(
            "Password", type="password", help="Database password"
        )
        sslmode = st.selectbox(
            "SSL Mode",
            options=["require", "prefer", "disable", "verify-ca", "verify-full"],
            index=0,
            help="SSL connection mode",
        )

    # Data Files Section
    st.header("Data Files")

    field_data_file = st.file_uploader(
        "Field Data CSV - Profiles (required)",
        type=["csv"],
        help="CSV file containing field/plot data with coordinates (site and profile information)",
    )

    soil_chem_file = st.file_uploader(
        "Soil Chemistry CSV - Specimens/Elements",
        type=["csv"],
        help="CSV file containing soil chemistry lab results (specimen and element data)",
    )

    spectral_file = st.file_uploader(
        "Spectral Data CSV - Specimens/Elements",
        type=["csv"],
        help="CSV file containing spectral derived data (specimen and element data)",
    )

    # Config File Section
    st.header("Configuration")

    config_option = st.radio(
        "Config file",
        options=["Use default (config.json)", "Upload custom config"],
        help="Configuration file with field mapping rules",
    )

    config_file = None
    if config_option == "Upload custom config":
        config_file = st.file_uploader(
            "Custom Config JSON",
            type=["json"],
            help="Custom configuration file with mapping rules",
        )

    # Load config early so the editor can use it
    config_dict = None
    etl_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    default_config_path = os.path.join(etl_dir, "config.json")
    if config_option == "Use default (config.json)":
        # Try config.json first, fall back to config_example.json in etl/ or parent dir
        candidate_paths = [
            default_config_path,
            os.path.join(etl_dir, "config_example.json"),
            os.path.join(os.path.dirname(etl_dir), "config_example.json"),
        ]
        for path in candidate_paths:
            try:
                with open(path, 'r') as f:
                    config_dict = json.load(f)
                break
            except Exception:
                continue
    elif config_file:
        try:
            config_file.seek(0)
            config_dict = json.load(config_file)
            config_file.seek(0)
        except Exception:
            pass

    # Load schema for the config editor
    config_schema = load_config_schema()

    # Config editor toggle
    if config_dict:
        show_editor = st.checkbox(
            "View / Edit configuration mapping",
            key="show_config_editor",
        )

        if show_editor:
            # Collect available CSV headers for selectbox-based editing
            available_headers = {}
            if field_data_file:
                available_headers["field"] = get_csv_headers(field_data_file)
            if soil_chem_file:
                available_headers["specimen"] = get_csv_headers(soil_chem_file)
            if spectral_file:
                available_headers["spectral"] = get_csv_headers(spectral_file)

            with st.container(border=True):
                edited = render_config_editor(config_dict, available_headers, config_schema)
                st.session_state.edited_config = edited
                # Use the edited config for validation and ETL
                config_dict = edited

                st.divider()
                col_dl, col_info = st.columns([1, 2])
                with col_dl:
                    st.download_button(
                        "Download edited config",
                        data=json.dumps(edited, indent=2),
                        file_name="config_edited.json",
                        mime="application/json",
                    )
                with col_info:
                    st.caption("Download the edited configuration to reuse it later.")
        else:
            # Editor hidden - reset edited config so we use the original
            st.session_state.edited_config = None

    # Options Section
    st.header("Options")

    with st.container(border=True):
        delete_project = st.checkbox(
            "🗑️ Delete existing project data before import",
            help="Remove all existing data for this project before importing new data",
        )
        if delete_project:
            st.error(
                "⚠️ **Warning:** This will permanently delete all existing data for this project "
                "before importing. This action cannot be undone."
            )

    # Validation - track required fields separately from column validation
    required_fields_ok = True
    validation_messages = []

    if not field_data_file:
        required_fields_ok = False
        validation_messages.append("Field data CSV is required")

    if not soil_chem_file and not spectral_file:
        required_fields_ok = False
        validation_messages.append(
            "At least one of Soil Chemistry CSV or Spectral Data CSV is required"
        )

    if not host:
        required_fields_ok = False
        validation_messages.append("Database host is required")

    if not user:
        required_fields_ok = False
        validation_messages.append("Database username is required")

    if not dbname:
        required_fields_ok = False
        validation_messages.append("Database name is required")

    if not password:
        required_fields_ok = False
        validation_messages.append("Database password is required")

    if config_option == "Upload custom config" and not config_file:
        required_fields_ok = False
        validation_messages.append("Custom config file is required when selected")

    # Column validation against config
    column_validation_errors = []

    # Display project info from config
    if config_dict:
        project = config_dict.get("project", {})
        project_name = project.get("name", "Unknown")
        project_desc = project.get("description", "")

        st.info(f"**Project:** {project_name}" + (f"  \n{project_desc}" if project_desc else ""))

    # Validate CSV columns against config
    columns_ok = True
    if config_dict:
        # Validate field data CSV
        if field_data_file:
            field_headers = get_csv_headers(field_data_file)
            is_valid, missing = validate_csv_against_config(config_dict, field_headers, "field")
            if not is_valid:
                columns_ok = False
                column_validation_errors.append(
                    ("Field Data CSV", missing)
                )

        # Validate soil chemistry CSV
        if soil_chem_file:
            chem_headers = get_csv_headers(soil_chem_file)
            is_valid, missing = validate_csv_against_config(config_dict, chem_headers, "specimen_chemistry")
            if not is_valid:
                columns_ok = False
                column_validation_errors.append(
                    ("Soil Chemistry CSV", missing)
                )

        # Validate spectral CSV
        if spectral_file:
            spectral_headers = get_csv_headers(spectral_file)
            is_valid, missing = validate_csv_against_config(config_dict, spectral_headers, "specimen_spectral")
            if not is_valid:
                columns_ok = False
                column_validation_errors.append(
                    ("Spectral Data CSV", missing)
                )

    # Show validation messages (required fields - red/error)
    if validation_messages:
        for msg in validation_messages:
            st.error(msg)

    # Show column validation errors
    skip_column_validation = False
    if column_validation_errors:
        total_missing = sum(len(cols) for _, cols in column_validation_errors)
        files_affected = len(column_validation_errors)

        # Build the warning content with details and checkbox inside
        with st.container(border=True):
            st.markdown(
                f"⚠️ **Column Validation:** Your CSV files are missing {total_missing} column(s) "
                f"that are defined in the configuration file."
            )

            for file_name, missing_cols in column_validation_errors:
                st.markdown(f"**{file_name}:** `{', '.join(sorted(missing_cols))}`")

            st.markdown("")  # Spacing
            skip_column_validation = st.checkbox(
                "Proceed anyway (I know these columns are not needed)",
                help="Check this if you know the missing columns are not used for your data import",
            )

        if skip_column_validation:
            columns_ok = True  # Only re-enable column validation

    # Determine if we can run (required fields AND columns must be ok)
    can_run = required_fields_ok and columns_ok

    # Show success if files are valid
    if config_dict and not column_validation_errors:
        valid_files = []
        if field_data_file:
            valid_files.append("Field Data")
        if soil_chem_file:
            valid_files.append("Soil Chemistry")
        if spectral_file:
            valid_files.append("Spectral Data")
        if valid_files:
            st.success(f"Column validation passed for: {', '.join(valid_files)}")

    # Run Button
    st.divider()

    # Disable button if ETL is running or validation failed
    button_disabled = not can_run or st.session_state.etl_running
    button_label = "Running ETL..." if st.session_state.etl_running else "Run ETL"

    if st.button(button_label, type="primary", disabled=button_disabled, use_container_width=True):
        # Mark ETL as running
        st.session_state.etl_running = True
        st.rerun()

    # Check if we should run ETL (button was clicked and we're now in running state)
    if st.session_state.etl_running:
        # Save uploaded files to temp locations
        field_data_path = save_uploaded_file(field_data_file)
        soil_chem_path = save_uploaded_file(soil_chem_file)
        spectral_path = save_uploaded_file(spectral_file)

        # Determine config path: edited config > uploaded file > default
        if st.session_state.get("edited_config"):
            # Write edited config to a temp file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp:
                json.dump(st.session_state["edited_config"], tmp, indent=2)
                config_path = tmp.name
        else:
            config_path = save_uploaded_file(config_file)

        # Use default config if not provided
        if config_path is None:
            config_path = default_config_path

        # Create output area
        st.subheader("ETL Output")
        timer_container = st.empty()

        # Track start time
        start_time = time.time()

        # Container to hold results from the thread
        etl_result = {"done": False, "success": None, "logs": "", "error": None}

        def run_etl():
            """Run ETL in background thread."""
            with capture_logs() as log_handler:
                try:
                    success = process_data_bulk(
                        field_data_file_path=field_data_path,
                        config_file_path=config_path,
                        soil_chem_data_file_path=soil_chem_path,
                        spectral_derived_data_file=spectral_path,
                        dbname=dbname,
                        user=user,
                        password=password,
                        host=host,
                        port=port,
                        sslmode=sslmode,
                        delete_project=delete_project,
                        erase=False,
                    )
                    etl_result["success"] = success
                    etl_result["logs"] = log_handler.get_logs() or "No logs captured"
                except Exception as e:
                    etl_result["success"] = False
                    etl_result["logs"] = log_handler.get_logs() or "No logs captured"
                    etl_result["error"] = str(e)
                finally:
                    etl_result["done"] = True

        # Start ETL in background thread
        etl_thread = threading.Thread(target=run_etl)
        etl_thread.start()

        # Update timer while ETL is running
        while not etl_result["done"]:
            elapsed = time.time() - start_time
            if elapsed >= 60:
                minutes = int(elapsed // 60)
                seconds = elapsed % 60
                elapsed_str = f"{minutes}m {seconds:.0f}s"
            else:
                elapsed_str = f"{elapsed:.0f}s"
            timer_container.info(f"⏱️ Running ETL... {elapsed_str}")
            time.sleep(1)

        # Wait for thread to fully complete
        etl_thread.join()

        # Calculate final duration
        duration = time.time() - start_time

        # Store result in session state
        st.session_state.etl_result = {
            "success": etl_result["success"],
            "logs": etl_result["logs"],
            "error": etl_result["error"],
            "duration": duration
        }

        # Cleanup temp files
        for path in [field_data_path, soil_chem_path, spectral_path, config_path]:
            if path and os.path.exists(path) and path.startswith(tempfile.gettempdir()):
                try:
                    os.unlink(path)
                except Exception:
                    pass

        # Reset running state and rerun to re-enable button
        st.session_state.etl_running = False
        st.rerun()

    # Display previous ETL result if available
    if st.session_state.etl_result is not None:
        st.subheader("ETL Output")
        result = st.session_state.etl_result

        # Format duration
        duration = result.get("duration", 0)
        if duration >= 60:
            minutes = int(duration // 60)
            seconds = duration % 60
            duration_str = f"{minutes}m {seconds:.1f}s"
        else:
            duration_str = f"{duration:.1f}s"

        if result["error"]:
            st.error(f"ETL error: {result['error']}")
            st.info(f"Duration: {duration_str}")
        elif result["success"]:
            st.success(f"ETL completed successfully in {duration_str}")
        else:
            st.error("ETL failed. Check the logs below for details.")
            st.info(f"Duration: {duration_str}")

        st.code(result["logs"], language="text")


if __name__ == "__main__":
    main()
