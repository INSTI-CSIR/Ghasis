#!/usr/bin/env python3
# coding:utf-8
"""
ETL (Extract, Transform, Load) tool for ISO 28258 soil databases.

This script ingests field data, soil chemistry data, and spectral data into a PostgreSQL database
following the ISO 28258 soil data model. Project-specific configuration is defined in config.json.
"""

import argparse
import json
import logging
import os
import sys
from typing import Any

import psycopg2

import etl_utils.utils as etl_utils
import field_data.utils as field
import soil_chem_data.utils as soilchem
import spectra_transformed_data.utils as spectratransformed


def get_version() -> str:
    """Read version from VERSION file."""
    version_file = os.path.join(os.path.dirname(__file__), "VERSION")
    try:
        with open(version_file) as f:
            return f.read().strip()
    except FileNotFoundError:
        return "unknown"


def get_config_value(config: dict, *keys, row: dict = None) -> Any:
    """
    Safely get a configuration value, supporting both column-based and default values.

    This function navigates nested config dictionaries and handles the pattern where
    a config can specify either a column_name (to read from CSV row) or a default_value.

    Args:
        config: The configuration dictionary
        *keys: Path of keys to navigate (e.g., 'specimen', 'organization', 'laboratory')
        row: Optional CSV row dictionary to read column values from

    Returns:
        The value from the row (if column_name specified and exists),
        or default_value, or None
    """
    # Navigate to the target config node
    current = config
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return None

    if not isinstance(current, dict):
        return current

    # Get column_name and default_value (support both 'default_value' and 'name' keys)
    column_name = current.get('column_name', '')
    default_value = current.get('default_value') or current.get('name')

    # If we have a row and column_name, try to get from row
    if row is not None and column_name:
        # Case-insensitive column lookup
        row_lower = {k.lower(): v for k, v in row.items()}
        value = row_lower.get(column_name.lower())
        if value is not None and value != '' and value != 'NA':
            return value

    # Fall back to default_value or name
    if default_value is not None and default_value != '':
        return default_value

    return None


def get_column_value(row: dict, column_name: str, default: Any = None) -> Any:
    """
    Safely get a value from a CSV row with case-insensitive column lookup.

    Args:
        row: CSV row dictionary
        column_name: Column name to look up
        default: Default value if column not found or value is NA

    Returns:
        The value from the row or default
    """
    if not column_name:
        return default

    row_lower = {k.lower(): v for k, v in row.items()}
    value = row_lower.get(column_name.lower())

    if value is None or value == '' or value == 'NA':
        return default

    return value


def check_if_values_exist(search_results: list, rules: dict) -> bool:
    """
    Check if any numeric values exist in the search results based on the rules provided.

    Args:
        search_results: List of dictionaries containing the search results
        rules: Dictionary mapping column names to their config details

    Returns:
        True if at least one valid numeric value exists, False otherwise
    """
    if not search_results:
        return False

    for row in search_results:
        row_keys_lower = {k.lower() for k in row.keys()}
        for column_name in rules.keys():
            if column_name.lower() in row_keys_lower:
                value = row.get(column_name) or row.get(column_name.lower())
                if value and etl_utils.is_number(value):
                    return True
    return False


def build_rules_dict(config_list: list, laboratory_type: str = None) -> dict:
    """
    Build a lookup dictionary from a list of config items.

    Transforms a list like:
        [{"column_name": "pH", "db_property_uri": "...", ...}, ...]
    Into a dict like:
        {"pH": {"db_property_uri": "...", ...}, ...}

    Args:
        config_list: List of config dictionaries with column_name keys
        laboratory_type: Optional filter - only include items matching this laboratory_type

    Returns:
        Dictionary keyed by column_name
    """
    result = {}
    for item in config_list:
        if not isinstance(item, dict) or "column_name" not in item:
            continue

        # Filter by laboratory_type if specified
        if laboratory_type is not None:
            item_lab_type = item.get("laboratory_type")
            if item_lab_type != laboratory_type:
                continue

        result[item["column_name"]] = {k: v for k, v in item.items() if k != "column_name"}

    return result


def has_laboratory_types(config_list: list) -> bool:
    """
    Check if any items in the config list have laboratory_type field.

    This is used to detect multi-laboratory mode (e.g., Ethiopia with melich3/basicwet).

    Args:
        config_list: List of config dictionaries

    Returns:
        True if any item has laboratory_type, False otherwise
    """
    for item in config_list:
        if isinstance(item, dict) and "laboratory_type" in item:
            return True
    return False


def get_laboratory_types(config_list: list) -> set:
    """
    Get unique laboratory_type values from config list.

    Args:
        config_list: List of config dictionaries

    Returns:
        Set of unique laboratory_type values
    """
    types = set()
    for item in config_list:
        if isinstance(item, dict) and "laboratory_type" in item:
            types.add(item["laboratory_type"])
    return types


def build_descriptive_results_dict(config_input) -> dict:
    """
    Build a lookup dictionary for descriptive results.

    Supports two input formats:
    1. List format (GhaSIS style):
        [{"column_name": "FAO88", "db_uri_code": "..."}, ...]
    2. Dict format (Ethiopia style):
        {"topography": {"db_uri_code": "..."}, "landuse": {"db_uri_code": "..."}, ...}

    Returns a dict like:
        {"fao88": "...", "topography": "...", ...}  (case-insensitive keys)

    Args:
        config_input: List or dict of descriptive result configs

    Returns:
        Dictionary mapping column names (lowercase) to db_uri_code
    """
    result = {}

    # Handle dict format (Ethiopia style): {"column_name": {"db_uri_code": "..."}, ...}
    if isinstance(config_input, dict):
        for col_name, config in config_input.items():
            if isinstance(config, dict):
                db_uri = config.get("db_uri_code", "")
                if col_name and db_uri:
                    result[col_name.lower()] = db_uri
        return result

    # Handle list format (GhaSIS style): [{"column_name": "...", "db_uri_code": "..."}, ...]
    for item in config_input:
        col_name = item.get("column_name", "")
        db_uri = item.get("db_uri_code", "")
        if col_name and db_uri:
            result[col_name.lower()] = db_uri
    return result


def build_specimen_descriptive_results_dict(config_input) -> dict:
    """
    Build a lookup dictionary for specimen/element descriptive results.

    Uses db_uri_code (consistent with plot descriptive pattern) for
    URI-based property lookup.

    Supports two input formats:
    1. List format (GhaSIS style):
        [{"column_name": "COAsFrg", "db_uri_code": "w3id.org/glosis/model/..."}, ...]
    2. Dict format (Ethiopia style):
        {"COAsFrg": {"db_uri_code": "w3id.org/glosis/model/..."}, ...}

    Returns a dict like:
        {"coasfrg": "w3id.org/glosis/model/...", ...}  (case-insensitive keys)

    Args:
        config_input: List or dict of specimen descriptive result configs

    Returns:
        Dictionary mapping column names (lowercase) to db_uri_code
    """
    result = {}

    # Handle dict format (Ethiopia style): {"column_name": {"db_uri_code": "..."}, ...}
    if isinstance(config_input, dict):
        for col_name, config in config_input.items():
            if isinstance(config, dict):
                # Support both db_uri_code and db_property_uri for flexibility
                db_uri = config.get("db_uri_code", "") or config.get("db_property_uri", "")
                if col_name and db_uri:
                    result[col_name.lower()] = db_uri
        return result

    # Handle list format (GhaSIS style): [{"column_name": "...", "db_uri_code": "..."}, ...]
    for item in config_input:
        col_name = item.get("column_name", "")
        db_uri = item.get("db_uri_code", "")
        if col_name and db_uri:
            result[col_name.lower()] = db_uri
    return result


def insert_specimen_and_results(
    cur,
    data: list,
    plot_code: str,
    plot_id: int,
    laboratory: str,
    rules: dict,
    insert_result_func,
    field_row: dict = None,
    sample_id_column: str = 'sample_id',
    specimen_code_column: str = 'layerid',
    upper_depth_column: str = 'updpth',
    lower_depth_column: str = 'lowdpth',
    text_rules: dict = None,
    has_text_support: bool = False,
    descriptive_rules: dict = None,
    has_desc_support: bool = False,
    processed_rows: set = None
) -> None:
    """
    Generic function to insert specimens and their results from chemistry/spectral data.

    Each row in the data that matches the plot_code creates a separate specimen,
    with depth and code information extracted from field data first, then chemistry data.

    Args:
        cur: Database cursor
        data: List of data rows to search
        plot_code: Plot code to search for
        plot_id: Plot ID for the specimen
        laboratory: Laboratory name (can be None)
        rules: Dictionary of column rules for numeric results
        insert_result_func: Function to call for inserting each numeric result
        field_row: Field data row to try first for depth/code values
        sample_id_column: Column name to use for joining chemistry/spectral data with plot_code
        specimen_code_column: Column name for specimen code in the data
        upper_depth_column: Column name for upper depth in the data
        lower_depth_column: Column name for lower depth in the data
        text_rules: Optional dictionary of column rules for text results
        has_text_support: Whether the database supports text observations
        descriptive_rules: Optional dictionary of column rules for descriptive results
        has_desc_support: Whether the database supports specimen descriptive observations
        processed_rows: Optional set to track processed rows (prevents duplicates from whitespace)
    """
    search_results = etl_utils.search_data(
        data, sample_id_column, plot_code,
        case_insensitive=True, partial_match=False
    )

    if not search_results:
        return

    # Process each row as a separate specimen
    for row in search_results:
        # Skip rows that have already been processed (prevents duplicates from whitespace variations)
        row_id = id(row)
        if processed_rows is not None:
            if row_id in processed_rows:
                continue
            processed_rows.add(row_id)
        row_keys_lower = {k.lower(): k for k in row.keys()}

        # Check if this row has any valid result values (numeric, text, or descriptive)
        has_values = False
        for column_name in rules.keys():
            original_key = row_keys_lower.get(column_name.lower())
            if original_key:
                value = row[original_key]
                if value and etl_utils.is_number(value):
                    has_values = True
                    break

        # Also check text rules if no numeric values found
        if not has_values and text_rules and has_text_support:
            for column_name in text_rules.keys():
                original_key = row_keys_lower.get(column_name.lower())
                if original_key:
                    value = row[original_key]
                    if value and value != 'NA' and str(value).strip():
                        has_values = True
                        break

        # Also check descriptive rules if no other values found
        if not has_values and descriptive_rules and has_desc_support:
            for column_name in descriptive_rules.keys():
                original_key = row_keys_lower.get(column_name.lower())
                if original_key:
                    value = row[original_key]
                    if value and value != 'NA' and str(value).strip():
                        has_values = True
                        break

        if not has_values:
            continue

        # Extract specimen info - try field data first, then chemistry/spectral data
        # (same approach as bulk ETL)
        specimen_code = None
        specimen_upper_depth = None
        specimen_lower_depth = None

        # Build field row key lookup (case-insensitive)
        field_keys_lower = {}
        if field_row:
            field_keys_lower = {k.lower(): k for k in field_row.keys()}

        if specimen_code_column:
            # Try field data first, then chemistry/spectral data
            if field_keys_lower:
                code_key = field_keys_lower.get(specimen_code_column.lower())
                if code_key:
                    specimen_code = field_row.get(code_key)
            if not specimen_code:
                code_key = row_keys_lower.get(specimen_code_column.lower())
                if code_key:
                    specimen_code = row.get(code_key)

        if upper_depth_column:
            # Try field data first, then chemistry/spectral data
            if field_keys_lower:
                depth_key = field_keys_lower.get(upper_depth_column.lower())
                if depth_key and field_row.get(depth_key):
                    try:
                        specimen_upper_depth = int(float(field_row[depth_key]))
                    except (ValueError, TypeError):
                        pass
            if specimen_upper_depth is None:
                depth_key = row_keys_lower.get(upper_depth_column.lower())
                if depth_key and row.get(depth_key):
                    try:
                        specimen_upper_depth = int(float(row[depth_key]))
                    except (ValueError, TypeError):
                        pass

        if lower_depth_column:
            # Try field data first, then chemistry/spectral data
            if field_keys_lower:
                depth_key = field_keys_lower.get(lower_depth_column.lower())
                if depth_key and field_row.get(depth_key):
                    try:
                        specimen_lower_depth = int(float(field_row[depth_key]))
                    except (ValueError, TypeError):
                        pass
            if specimen_lower_depth is None:
                depth_key = row_keys_lower.get(lower_depth_column.lower())
                if depth_key and row.get(depth_key):
                    try:
                        specimen_lower_depth = int(float(row[depth_key]))
                    except (ValueError, TypeError):
                        pass

        # Insert specimen for this row
        inserted_specimen = field.insert_specimen(
            cur, plot_id, laboratory, specimen_code,
            specimen_upper_depth, specimen_lower_depth
        )

        if not inserted_specimen:
            continue

        # Insert numeric results for this specimen from this row
        for column_name, config_details in rules.items():
            original_key = row_keys_lower.get(column_name.lower())
            if original_key:
                value = row[original_key]
                if value and etl_utils.is_number(value):
                    insert_result_func(cur, inserted_specimen, config_details, value)

        # Insert text results for this specimen from this row
        if text_rules and has_text_support:
            for column_name, config_details in text_rules.items():
                original_key = row_keys_lower.get(column_name.lower())
                if original_key:
                    value = row[original_key]
                    if value and value != 'NA' and str(value).strip():
                        field.insert_text_specimen(
                            cur,
                            inserted_specimen,
                            config_details.get("db_property_uri"),
                            str(value)
                        )

        # Insert descriptive results for this specimen from this row
        if descriptive_rules and has_desc_support:
            for column_name, db_uri in descriptive_rules.items():
                original_key = row_keys_lower.get(column_name.lower())
                if original_key:
                    value = row[original_key]
                    if value and value != 'NA' and str(value).strip():
                        field.insert_desc_specimen(
                            cur,
                            inserted_specimen,
                            db_uri,
                            str(value)
                        )


def insert_soilchem_result(cur, specimen_id: int, config: dict, value: Any) -> None:
    """Insert a soil chemistry result."""
    soilchem.insert_soil_chem_result(
        cur,
        specimen_id,
        config.get("db_property_uri"),
        config.get("db_procedure_uri"),
        config.get("db_unit_uri"),
        value
    )


def insert_spectral_result(cur, specimen_id: int, config: dict, value: Any, laboratory: str) -> None:
    """Insert a spectral derived result."""
    spectratransformed.insert_spectral_derived_result(
        cur,
        specimen_id,
        config.get("db_property_uri"),
        config.get("db_procedure_uri"),
        config.get("db_unit_uri"),
        config.get("model"),
        laboratory,
        value
    )


def check_plot_phys_chem_support(cur) -> bool:
    """
    Check if the database supports plot-level physico-chemical observations.

    This checks for the v1.7+ schema that includes observation_phys_chem_plot
    and result_phys_chem_plot tables.

    Args:
        cur: Database cursor

    Returns:
        True if plot phys_chem tables exist, False otherwise
    """
    try:
        cur.execute("""
            SELECT EXISTS (
                SELECT 1 FROM information_schema.tables
                WHERE table_schema = 'core'
                AND table_name = 'result_phys_chem_plot'
            )
        """)
        return cur.fetchone()[0]
    except Exception:
        return False


def check_text_support(cur) -> bool:
    """
    Check if the database supports free text observations.

    This checks for the text extension that includes property_text,
    observation_text_*, and result_text_* tables.

    Args:
        cur: Database cursor

    Returns:
        True if text tables exist, False otherwise
    """
    try:
        cur.execute("""
            SELECT EXISTS (
                SELECT 1 FROM information_schema.tables
                WHERE table_schema = 'core'
                AND table_name = 'result_text_plot'
            )
        """)
        return cur.fetchone()[0]
    except Exception:
        return False


def check_specimen_desc_support(cur) -> bool:
    """
    Check if the database supports specimen descriptive observations with URI.

    This checks for the etl_insert_result_desc_specimen function which
    requires the property_desc_specimen table to have a 'uri' column.

    Args:
        cur: Database cursor

    Returns:
        True if specimen descriptive with URI is supported, False otherwise
    """
    try:
        cur.execute("""
            SELECT EXISTS (
                SELECT 1 FROM information_schema.columns
                WHERE table_schema = 'core'
                AND table_name = 'property_desc_specimen'
                AND column_name = 'uri'
            )
        """)
        return cur.fetchone()[0]
    except Exception:
        return False


def check_bridge_function_exists(cur) -> bool:
    """
    Check if the bridge_process_all function exists (bridge extension).

    Args:
        cur: Database cursor

    Returns:
        True if bridge function exists, False otherwise
    """
    try:
        cur.execute("""
            SELECT EXISTS (
                SELECT 1 FROM information_schema.routines
                WHERE routine_schema = 'core'
                AND routine_name = 'bridge_process_all'
            )
        """)
        return cur.fetchone()[0]
    except Exception:
        return False


def run_bridge_if_available(cur) -> bool:
    """
    Run the bridge processing function if it exists.

    This is an optional post-ETL step that synchronizes data with external systems.
    If the bridge extension is not installed, this function does nothing.

    Args:
        cur: Database cursor

    Returns:
        True if bridge was executed, False if not available
    """
    if not check_bridge_function_exists(cur):
        return False

    try:
        logging.info('Running bridge synchronization...')
        cur.execute("SELECT core.bridge_process_all(NULL, 'specimen', NULL)")
        result = cur.fetchone()
        if result:
            logging.info('Bridge synchronization completed: %s', result[0])
        else:
            logging.info('Bridge synchronization completed')
        return True
    except psycopg2.Error as err:
        logging.warning('Bridge synchronization failed: %s', err)
        return False


def delete_project_data(cur, project_name: str) -> None:
    """
    Delete all data for a specific project using the database function.

    Args:
        cur: Database cursor
        project_name: Name of the project to delete data for
    """
    logging.info('Deleting existing data for project "%s"...', project_name)
    try:
        cur.execute("SELECT * FROM core.etl_delete_project_data(%s)", (project_name,))
        result = cur.fetchone()
        if result:
            logging.info(
                'Deleted: %d sites, %d plots, %d specimens',
                result[0], result[1], result[2]
            )
    except psycopg2.Error as err:
        logging.warning('Could not delete project data: %s', err)
        # Don't raise - project might not exist yet


def erase_all_data(cur) -> None:
    """
    Delete all site/plot/specimen/result data from all projects.

    Args:
        cur: Database cursor
    """
    logging.warning('ERASING ALL DATA from all projects...')
    try:
        cur.execute("SELECT * FROM core.etl_erase_all_data()")
        result = cur.fetchone()
        if result:
            logging.info(
                'Erased: %d sites, %d plots, %d specimens',
                result[0], result[1], result[2]
            )
    except psycopg2.Error as err:
        raise SystemExit(f"Failed to erase data: {err}")


def process_data(
    field_data_file_path: str,
    config_file_path: str = None,
    soil_chem_data_file_path: str = None,
    spectral_derived_data_file: str = None,
    dbname: str = 'mydatabase',
    user: str = 'postgres',
    password: str = 'mypassword',
    host: str = 'localhost',
    port: str = '5432',
    sslmode: str = 'require',
    delete_project: bool = False,
    erase: bool = False
) -> bool:
    """
    Process field data, soil chemistry data, and spectral data.

    Reads the data files and inserts records into the database following
    the ISO 28258 data model.

    Args:
        field_data_file_path: Path to the field data CSV file
        config_file_path: Path to the config JSON file (default: config.json)
        soil_chem_data_file_path: Path to the soil chemistry data CSV file (optional)
        spectral_derived_data_file: Path to the spectral derived data CSV file (optional)
        dbname: Database name
        user: Database username
        password: Database password
        host: Database host
        port: Database port
        sslmode: SSL mode for connection
        delete_project: Whether to delete this project's data before inserting
        erase: Whether to erase ALL data before inserting

    Returns:
        True if successful, False otherwise
    """
    logging.debug('ETL started for field data')

    # Read config file
    if config_file_path is None:
        config_file_path = os.path.join(os.path.dirname(__file__), "config.json")

    with open(config_file_path) as f:
        config_json = json.load(f)

    mapping_rules = config_json['project']['mapping_rules']

    # Read field data file
    field_data = etl_utils.open_data_file(field_data_file_path)
    if not field_data:
        logging.error('Field data could not be read. Exiting ETL process.')
        return False

    # Read optional data files
    soil_chem_data = None
    spectral_data = None

    if soil_chem_data_file_path:
        soil_chem_data = etl_utils.open_data_file(soil_chem_data_file_path)
        if not soil_chem_data:
            logging.error('Soil chem data could not be read. Exiting ETL process.')
            return False

    if spectral_derived_data_file:
        spectral_data = etl_utils.open_data_file(spectral_derived_data_file)
        if not spectral_data:
            logging.error('Spectral data could not be read. Exiting ETL process.')
            return False

    # Pre-build rule dictionaries (moved outside loop for performance)
    phys_chem_results_config = mapping_rules.get("specimen", {}).get("phys_chem_results", [])

    # Detect multi-laboratory mode (configs with laboratory_type field in phys_chem_results)
    multi_lab_mode = has_laboratory_types(phys_chem_results_config)
    lab_types = get_laboratory_types(phys_chem_results_config) if multi_lab_mode else set()

    if multi_lab_mode:
        logging.info('Multi-laboratory mode detected (laboratory types: %s)', ', '.join(lab_types))
        # Build separate rules for each lab type
        soilchem_rules_by_lab = {
            lab_type: build_rules_dict(phys_chem_results_config, laboratory_type=lab_type)
            for lab_type in lab_types
        }
        soilchem_rules = {}  # Empty for single-lab code path
    else:
        # Single laboratory mode (GhaSIS style)
        soilchem_rules = build_rules_dict(phys_chem_results_config)
        soilchem_rules_by_lab = {}

    spectral_rules = build_rules_dict(
        mapping_rules.get("specimen", {}).get("spectra_derived_results", [])
    )
    descriptive_results_map = build_descriptive_results_dict(
        mapping_rules.get("plot", {}).get("descriptive_results", [])
    )
    plot_numeric_rules = build_rules_dict(
        mapping_rules.get("plot", {}).get("numeric_results", [])
    )
    plot_text_rules = build_rules_dict(
        mapping_rules.get("plot", {}).get("text_results", [])
    )
    specimen_text_rules = build_rules_dict(
        mapping_rules.get("specimen", {}).get("text_results", [])
    )
    specimen_descriptive_rules = build_specimen_descriptive_results_dict(
        mapping_rules.get("specimen", {}).get("descriptive_results", [])
    )

    # Flags for schema extension support (checked after DB connection)
    has_plot_phys_chem_support = False
    has_text_support = False
    has_specimen_desc_support = False

    # Get column name configurations
    site_config = mapping_rules.get('site', {})
    plot_config = mapping_rules.get('plot', {})
    specimen_config = mapping_rules.get('specimen', {})

    # Get sample_id column for joining chemistry/spectral data (default: 'sample_id')
    sample_id_column = specimen_config.get('sample_id_column', {}).get('column_name', 'sample_id')

    # Connect to database
    try:
        conn = psycopg2.connect(
            host=host,
            dbname=dbname,
            user=user,
            password=password,
            port=port,
            sslmode=sslmode
        )
        cur = conn.cursor()
    except psycopg2.Error as err:
        logging.error('Failed to connect to database: %s', err)
        return False

    try:
        project_name = config_json['project']['name']

        # Check if database supports plot-level phys_chem (v1.7+ schema)
        has_plot_phys_chem_support = check_plot_phys_chem_support(cur)
        if plot_numeric_rules:
            if has_plot_phys_chem_support:
                logging.info('Plot numeric results enabled (v1.7+ schema detected)')
            else:
                logging.warning(
                    'Plot numeric_results configured but database lacks v1.7 schema. '
                    'Skipping plot numeric results. Run the v1.7 migration to enable.'
                )

        # Check if database supports free text observations
        has_text_support = check_text_support(cur)
        if plot_text_rules or specimen_text_rules:
            if has_text_support:
                logging.info('Text results enabled (text extension detected)')
            else:
                logging.warning(
                    'text_results configured but database lacks text extension. '
                    'Skipping text results. Run the text extension migration to enable.'
                )

        # Check if database supports specimen descriptive observations with URI
        has_specimen_desc_support = check_specimen_desc_support(cur)
        if specimen_descriptive_rules:
            if has_specimen_desc_support:
                logging.info('Specimen descriptive results enabled (URI column detected)')
            else:
                logging.warning(
                    'specimen descriptive_results configured but database lacks URI column. '
                    'Skipping specimen descriptive results. Run the schema migration to enable.'
                )

        # Handle data deletion options
        if erase:
            erase_all_data(cur)
        elif delete_project:
            delete_project_data(cur, project_name)
        processed_data = 0
        last_logged_percentage = -1
        total_records = len(field_data)

        # Track processed chemistry/spectral rows to prevent duplicates from whitespace variations
        processed_chem_rows = set()
        processed_spectral_rows = set()

        # Process each row of field data
        for row in field_data:
            # Get site position
            latitude = get_column_value(
                row,
                site_config.get('position', {}).get('latitude', {}).get('column_name')
            )
            longitude = get_column_value(
                row,
                site_config.get('position', {}).get('longitude', {}).get('column_name')
            )
            altitude = get_column_value(
                row,
                site_config.get('position', {}).get('altitude', {}).get('column_name')
            )

            if not project_name or not latitude or not longitude:
                logging.error(
                    'Project name, latitude, and longitude are required for site. '
                    'Skipping row.'
                )
                processed_data += 1
                continue

            # Insert site
            site_id = field.insert_site(cur, project_name, latitude, longitude)

            # Insert individual (surveyor)
            individual_id = None
            individual_name = get_column_value(
                row,
                plot_config.get('plot_individual', {}).get('column_name')
            )
            if individual_name:
                individual_id = field.insert_individual(cur, individual_name)

            # Get plot data
            plot_code = get_column_value(
                row,
                plot_config.get('plot_code', {}).get('column_name')
            )
            plot_timestamp = get_column_value(
                row,
                plot_config.get('time_stamp', {}).get('column_name')
            )
            plot_position_accuracy = get_column_value(
                row,
                plot_config.get('positional_accuracy', {}).get('column_name')
            )
            plot_latitude = get_column_value(
                row,
                plot_config.get('position', {}).get('latitude', {}).get('column_name')
            )
            plot_longitude = get_column_value(
                row,
                plot_config.get('position', {}).get('longitude', {}).get('column_name')
            )
            slope_up = get_column_value(
                row,
                plot_config.get('slope_up', {}).get('column_name')
            )
            slope_down = get_column_value(
                row,
                plot_config.get('slope_down', {}).get('column_name')
            )

            # Insert plot
            plot_id = None
            if plot_code and site_id:
                plot_id = field.insert_plot(
                    cur, plot_code, site_id, altitude, plot_timestamp,
                    plot_position_accuracy, plot_latitude or latitude,
                    plot_longitude or longitude
                )

            # Insert plot_individual association
            if plot_id and individual_id:
                field.insert_plot_individual(cur, plot_id, individual_id)

            # Insert plot descriptive observations (FIXED: proper list lookup)
            if plot_id:
                for key, value in row.items():
                    key_lower = key.lower()
                    if key_lower in descriptive_results_map and value:
                        db_uri = descriptive_results_map[key_lower]
                        field.insert_desc_plot(cur, plot_id, db_uri, value)

            # Insert plot numeric (phys_chem) results (requires v1.7+ schema)
            if plot_id and plot_numeric_rules and has_plot_phys_chem_support:
                row_keys_lower = {k.lower(): k for k in row.keys()}
                for column_name, config_details in plot_numeric_rules.items():
                    original_key = row_keys_lower.get(column_name.lower())
                    if original_key:
                        value = row[original_key]
                        if value and etl_utils.is_number(value):
                            field.insert_phys_chem_plot(
                                cur,
                                plot_id,
                                config_details.get("db_property_uri"),
                                config_details.get("db_procedure_uri"),
                                config_details.get("db_unit_uri"),
                                value
                            )

            # Insert plot text results (requires text extension)
            if plot_id and plot_text_rules and has_text_support:
                row_keys_lower = {k.lower(): k for k in row.keys()}
                for column_name, config_details in plot_text_rules.items():
                    original_key = row_keys_lower.get(column_name.lower())
                    if original_key:
                        value = row[original_key]
                        if value and value != 'NA':
                            field.insert_text_plot(
                                cur,
                                plot_id,
                                config_details.get("db_property_uri"),
                                str(value)
                            )

            # Get column names for specimen data
            specimen_code_column = specimen_config.get('code', {}).get('column_name', '')
            specimen_upper_depth_column = specimen_config.get('upper_depth', {}).get('column_name', '')
            specimen_lower_depth_column = specimen_config.get('lower_depth', {}).get('column_name', '')

            # Get organization config for laboratory info
            org_config = specimen_config.get('organization', {})

            # Get spectral laboratory (same for both modes)
            laboratory_spectral = get_config_value(
                mapping_rules, 'specimen', 'organization', 'laboratory_spectral',
                row=row
            )

            # Insert soil chemistry specimen and results
            if soil_chem_data is not None and plot_id:
                if multi_lab_mode:
                    # Multi-laboratory mode - creates separate specimens for each laboratory type
                    # Map laboratory_type to config key for getting lab name
                    lab_type_to_config_key = {
                        'melich3': 'laboratory_melich3',
                        'basicwet': 'laboratory_basic_wet_chem',
                    }

                    # Process each laboratory type separately
                    for lab_type in lab_types:
                        lab_rules = soilchem_rules_by_lab.get(lab_type, {})
                        if not lab_rules:
                            continue

                        # Get laboratory name for this type
                        config_key = lab_type_to_config_key.get(lab_type, f'laboratory_{lab_type}')
                        lab_config = org_config.get(config_key, {})

                        # Try to get lab name from column or default
                        lab_name_column = lab_config.get('column_name', '')
                        lab_name_default = lab_config.get('name', lab_config.get('default_value', ''))

                        # Get laboratory name (try field data row)
                        laboratory = lab_name_default
                        if lab_name_column:
                            row_keys_lower = {k.lower(): k for k in row.keys()}
                            lab_col_key = row_keys_lower.get(lab_name_column.lower())
                            if lab_col_key:
                                lab_value = row.get(lab_col_key)
                                if lab_value and lab_value != 'NA':
                                    laboratory = lab_value

                        # If laboratory is 'NA' or empty, set to None (specimen without organisation)
                        if not laboratory or laboratory == 'NA':
                            laboratory = None

                        # Use separate processed_rows set for each lab type to allow
                        # the same chemistry row to create specimens for different labs
                        insert_specimen_and_results(
                            cur, soil_chem_data, plot_code, plot_id,
                            laboratory, lab_rules,
                            insert_soilchem_result,
                            field_row=row,
                            sample_id_column=sample_id_column,
                            specimen_code_column=specimen_code_column,
                            upper_depth_column=specimen_upper_depth_column,
                            lower_depth_column=specimen_lower_depth_column,
                            text_rules=specimen_text_rules,
                            has_text_support=has_text_support,
                            descriptive_rules=specimen_descriptive_rules,
                            has_desc_support=has_specimen_desc_support,
                            processed_rows=None  # Don't deduplicate across lab types
                        )
                else:
                    # Single laboratory mode - one specimen per row with all results
                    laboratory = get_config_value(
                        mapping_rules, 'specimen', 'organization', 'laboratory',
                        row=row
                    )
                    insert_specimen_and_results(
                        cur, soil_chem_data, plot_code, plot_id,
                        laboratory, soilchem_rules,
                        insert_soilchem_result,
                        field_row=row,
                        sample_id_column=sample_id_column,
                        specimen_code_column=specimen_code_column,
                        upper_depth_column=specimen_upper_depth_column,
                        lower_depth_column=specimen_lower_depth_column,
                        text_rules=specimen_text_rules,
                        has_text_support=has_text_support,
                        descriptive_rules=specimen_descriptive_rules,
                        has_desc_support=has_specimen_desc_support,
                        processed_rows=processed_chem_rows
                    )

            # Insert spectral specimen and results
            if spectral_data is not None and plot_id:
                # Create wrapper for spectral result insertion (needs laboratory)
                def insert_spectral_with_lab(cur, specimen_id, config, value):
                    insert_spectral_result(cur, specimen_id, config, value, laboratory_spectral)

                insert_specimen_and_results(
                    cur, spectral_data, plot_code, plot_id,
                    laboratory_spectral, spectral_rules,
                    insert_spectral_with_lab,
                    field_row=row,
                    sample_id_column=sample_id_column,
                    specimen_code_column=specimen_code_column,
                    upper_depth_column=specimen_upper_depth_column,
                    lower_depth_column=specimen_lower_depth_column,
                    text_rules=specimen_text_rules,
                    has_text_support=has_text_support,
                    descriptive_rules=specimen_descriptive_rules,
                    has_desc_support=has_specimen_desc_support,
                    processed_rows=processed_spectral_rows
                )

            # Update progress
            processed_data += 1
            percentage_processed = round((processed_data / total_records) * 100, 1)
            if percentage_processed != last_logged_percentage:
                logging.info('Processed: %s%%', percentage_processed)
                last_logged_percentage = percentage_processed

        # Run bridge synchronization (if available)
        run_bridge_if_available(cur)

        conn.commit()
        logging.info('ETL process successfully finished.')
        return True

    except Exception as e:
        logging.error('ETL process failed: %s', e)
        conn.rollback()
        raise
    finally:
        conn.close()


def parse_arguments(argv: list) -> argparse.Namespace:
    """
    Parse command line arguments.

    Args:
        argv: Command line arguments

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description='ETL tool for ISO 28258 soil databases - imports soil data into PostgreSQL.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
  # Show version
  %(prog)s --version

Examples:
  # Import field data and soil chemistry data
  %(prog)s -u postgres -d mydb -H localhost -p password \\
    -F field_data.csv -C soil_chem.csv

  # Import with spectral data
  %(prog)s -u postgres -d mydb -H localhost -p password \\
    -F field_data.csv -C soil_chem.csv -S spectral.csv

  # Delete this project's data before import (reload)
  %(prog)s -u postgres -d mydb -H localhost -p password --delete-project \\
    -F field_data.csv -C soil_chem.csv

  # Use a different config file (multi-project)
  %(prog)s -u postgres -d mydb -H localhost -p password \\
    -c ethiopia_config.json -F field_data.csv -C soil_chem.csv

  # Erase ALL data from all projects (destructive!)
  %(prog)s -u postgres -d mydb -H localhost -p password \\
    --erase --yes-i-am-sure -F field_data.csv -C soil_chem.csv
        '''
    )

    parser.add_argument(
        '--version',
        action='version',
        version=f'%(prog)s {get_version()}'
    )

    # Database connection arguments
    db_group = parser.add_argument_group('Database Connection')
    db_group.add_argument(
        '-u', '--user',
        required=True,
        help='Database username'
    )
    db_group.add_argument(
        '-d', '--dbname',
        required=True,
        help='Database name'
    )
    db_group.add_argument(
        '-H', '--host',
        required=True,
        help='Database host'
    )
    db_group.add_argument(
        '-p', '--password',
        required=True,
        help='Database password'
    )
    db_group.add_argument(
        '-P', '--port',
        default='5432',
        help='Database port (default: 5432)'
    )
    db_group.add_argument(
        '-m', '--sslmode',
        default='require',
        help='SSL mode (default: require)'
    )

    # Data file arguments
    data_group = parser.add_argument_group('Data Files')
    data_group.add_argument(
        '-c', '--config',
        dest='config_file',
        help='Path to config JSON file (default: config.json in etl directory)'
    )
    data_group.add_argument(
        '-F', '--field-data',
        required=True,
        dest='field_data',
        help='Path to field data CSV file (required)'
    )
    data_group.add_argument(
        '-C', '--soil-chem-data',
        dest='soil_chem_data',
        help='Path to soil chemistry data CSV file'
    )
    data_group.add_argument(
        '-S', '--spectral-data',
        dest='spectral_data',
        help='Path to spectral derived data CSV file'
    )

    # Processing options
    options_group = parser.add_argument_group('Options')
    options_group.add_argument(
        '--delete-project',
        action='store_true',
        dest='delete_project',
        help='Delete this project\'s data before importing (project-scoped reload)'
    )
    options_group.add_argument(
        '--erase',
        action='store_true',
        help='Erase ALL data from all projects before importing (DESTRUCTIVE!)'
    )
    options_group.add_argument(
        '--yes-i-am-sure',
        action='store_true',
        dest='yes_i_am_sure',
        help='Required confirmation flag for --erase'
    )
    options_group.add_argument(
        '-l', '--log-level',
        dest='log_level',
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
        help='Log level (default: INFO)'
    )

    args = parser.parse_args(argv[1:])

    # Validate: must have at least one of soil_chem_data or spectral_data
    if not args.soil_chem_data and not args.spectral_data:
        parser.error(
            'At least one of --soil-chem-data (-C) or --spectral-data (-S) is required'
        )

    # Validate: --erase requires --yes-i-am-sure
    if args.erase and not args.yes_i_am_sure:
        parser.error(
            '--erase requires --yes-i-am-sure flag to confirm destructive operation'
        )

    # Validate: can't use both --delete-project and --erase
    if args.delete_project and args.erase:
        parser.error(
            'Cannot use both --delete-project and --erase. Choose one.'
        )

    return args


def main(argv: list) -> int:
    """
    Main entry point for the ETL tool.

    Args:
        argv: Command line arguments

    Returns:
        Exit code (0 for success, non-zero for failure)
    """
    args = parse_arguments(argv)

    # Configure logging
    logging.basicConfig(
        format='%(levelname)s: %(message)s',
        level=getattr(logging, args.log_level)
    )

    logging.info('ISO 28258 ETL v%s', get_version())

    # Log what we're processing
    data_types = ['field data']
    if args.soil_chem_data:
        data_types.append('soil chemistry data')
    if args.spectral_data:
        data_types.append('spectral data')
    logging.info('Processing %s', ', '.join(data_types))

    if args.delete_project:
        logging.info('Will delete existing project data before import')
    if args.erase:
        logging.warning('Will ERASE ALL DATA before import')

    # Run ETL
    success = process_data(
        field_data_file_path=args.field_data,
        config_file_path=args.config_file,
        soil_chem_data_file_path=args.soil_chem_data,
        spectral_derived_data_file=args.spectral_data,
        dbname=args.dbname,
        user=args.user,
        password=args.password,
        host=args.host,
        port=args.port,
        sslmode=args.sslmode,
        delete_project=args.delete_project,
        erase=args.erase
    )

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
