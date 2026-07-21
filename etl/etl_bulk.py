#!/usr/bin/env python3
# coding:utf-8
"""
Bulk ETL (Extract, Transform, Load) tool for ISO 28258 soil databases.

This is an optimized version of etl.py that uses batch inserts to dramatically
improve performance over network connections. Instead of one query per record,
it batches records and uses PostgreSQL bulk insert functions.

Performance improvement: ~50-100x faster over network connections.
"""

import argparse
import json
import logging
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

import psycopg2
import psycopg2.extras

import etl_utils.utils as etl_utils


def get_version() -> str:
    """Read version from VERSION file."""
    version_file = os.path.join(os.path.dirname(__file__), "VERSION")
    try:
        with open(version_file) as f:
            return f.read().strip()
    except FileNotFoundError:
        return "unknown"


# Batch size for bulk operations
BATCH_SIZE = 500


def get_config_value(config: dict, *keys, row: dict = None) -> Any:
    """
    Safely get a configuration value, supporting both column-based and default values.
    """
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
    """
    if not column_name:
        return default

    row_lower = {k.lower(): v for k, v in row.items()}
    value = row_lower.get(column_name.lower())

    if value is None or value == '' or value == 'NA':
        return default

    return value


def build_rules_dict(config_list: list, laboratory_type: str = None) -> dict:
    """
    Build a lookup dictionary from a list of config items.

    Args:
        config_list: List of config items with column_name and other fields
        laboratory_type: Optional filter - only include items matching this laboratory_type

    Returns:
        Dictionary mapping column_name to config details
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
    """Check if any items in the config list have laboratory_type field."""
    for item in config_list:
        if isinstance(item, dict) and "laboratory_type" in item:
            return True
    return False


def get_laboratory_types(config_list: list) -> set:
    """Get unique laboratory_type values from config list."""
    types = set()
    for item in config_list:
        if isinstance(item, dict) and "laboratory_type" in item:
            types.add(item["laboratory_type"])
    return types


def build_descriptive_results_dict(config_data) -> dict:
    """
    Build a lookup dictionary for descriptive results.

    Supports both:
    - Array format: [{"column_name": "col", "db_uri_code": "uri"}, ...]
    - Dictionary format: {"col": {"db_uri_code": "uri"}, ...} (key is column name)
    """
    result = {}

    if isinstance(config_data, list):
        # Array format: [{"column_name": ..., "db_uri_code": ...}, ...]
        for item in config_data:
            col_name = item.get("column_name", "")
            db_uri = item.get("db_uri_code", "") or item.get("db_property_uri", "")
            if col_name and db_uri:
                result[col_name.lower()] = db_uri
    elif isinstance(config_data, dict):
        # Dictionary format: {"column_name": {...}, ...} - key is the column name
        for col_name, item in config_data.items():
            if isinstance(item, dict):
                db_uri = item.get("db_uri_code", "") or item.get("db_property_uri", "")
                if db_uri:
                    result[col_name.lower()] = db_uri

    return result


def build_specimen_descriptive_results_dict(config_data) -> dict:
    """
    Build a lookup dictionary for specimen descriptive results.

    Supports both:
    - Array format: [{"column_name": "col", "db_uri_code": "uri"}, ...]
    - Dictionary format: {"col": {"db_uri_code": "uri"}, ...} (key is column name)
    """
    result = {}

    if isinstance(config_data, list):
        # Array format: [{"column_name": ..., "db_uri_code": ...}, ...]
        for item in config_data:
            col_name = item.get("column_name", "")
            db_uri = item.get("db_uri_code", "") or item.get("db_property_uri", "")
            if col_name and db_uri:
                result[col_name.lower()] = db_uri
    elif isinstance(config_data, dict):
        # Dictionary format: {"column_name": {...}, ...} - key is the column name
        for col_name, item in config_data.items():
            if isinstance(item, dict):
                db_uri = item.get("db_uri_code", "") or item.get("db_property_uri", "")
                if db_uri:
                    result[col_name.lower()] = db_uri

    return result


def check_plot_phys_chem_support(cur) -> bool:
    """Check if the database supports plot-level physico-chemical observations."""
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
    """Check if the database supports free text observations."""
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
    """Check if the database supports specimen descriptive observations with URI."""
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


def check_bulk_functions_exist(cur) -> bool:
    """Check if the bulk ETL functions have been installed."""
    try:
        cur.execute("""
            SELECT EXISTS (
                SELECT 1 FROM information_schema.routines
                WHERE routine_schema = 'core'
                AND routine_name = 'etl_bulk_insert_sites_projects'
            )
        """)
        return cur.fetchone()[0]
    except Exception:
        return False


def check_bridge_function_exists(cur) -> bool:
    """Check if the bridge_process_all function exists (bridge extension)."""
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

    Returns: True if bridge was executed, False if not available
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
    """Delete all data for a specific project."""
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


def erase_all_data(cur) -> None:
    """Delete all site/plot/specimen/result data from all projects."""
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


def bulk_insert_sites(cur, sites_data: List[dict], project_name: str) -> Dict[int, int]:
    """
    Bulk insert sites and link to project.

    Returns: Dict mapping row_index to site_id
    """
    if not sites_data:
        return {}

    json_data = json.dumps(sites_data)
    cur.execute(
        "SELECT * FROM core.etl_bulk_insert_sites_projects(%s, %s)",
        (json_data, project_name)
    )
    return {row[0]: row[1] for row in cur.fetchall()}


def bulk_insert_plots(cur, plots_data: List[dict]) -> Dict[int, Tuple[int, str]]:
    """
    Bulk insert plots.

    Returns: Dict mapping row_index to (plot_id, plot_code)
    """
    if not plots_data:
        return {}

    json_data = json.dumps(plots_data)
    cur.execute(
        "SELECT * FROM core.etl_bulk_insert_plots(%s)",
        (json_data,)
    )
    return {row[0]: (row[1], row[2]) for row in cur.fetchall()}


def bulk_insert_individuals(cur, individuals_data: List[dict]) -> Dict[str, int]:
    """
    Bulk insert individuals.

    Returns: Dict mapping name to individual_id
    """
    if not individuals_data:
        return {}

    json_data = json.dumps(individuals_data)
    cur.execute(
        "SELECT * FROM core.etl_bulk_insert_individuals(%s)",
        (json_data,)
    )
    return {row[0]: row[1] for row in cur.fetchall()}


def bulk_insert_plot_individuals(cur, associations: List[dict]) -> None:
    """Bulk insert plot_individual associations."""
    if not associations:
        return

    json_data = json.dumps(associations)
    cur.execute("SELECT core.etl_bulk_insert_plot_individuals(%s)", (json_data,))


def bulk_insert_specimens(cur, specimens_data: List[dict]) -> Dict[int, Tuple[int, str, str]]:
    """
    Bulk insert specimens.

    Returns: Dict mapping row_index to (specimen_id, specimen_code, plot_code)
    """
    if not specimens_data:
        return {}

    json_data = json.dumps(specimens_data)
    cur.execute(
        "SELECT * FROM core.etl_bulk_insert_specimens(%s)",
        (json_data,)
    )
    return {row[0]: (row[1], row[2], row[3]) for row in cur.fetchall()}


def bulk_insert_phys_chem_results(cur, results_data: List[dict]) -> Tuple[int, int]:
    """
    Bulk insert physico-chemical results for specimens.

    Returns: (inserted_count, skipped_count)
    """
    if not results_data:
        return (0, 0)

    json_data = json.dumps(results_data)
    cur.execute(
        "SELECT inserted_count, skipped_count FROM core.etl_bulk_insert_phys_chem_specimen_results(%s)",
        (json_data,)
    )
    result = cur.fetchone()
    return (result[0], result[1]) if result else (0, 0)


def bulk_insert_desc_plot_results(cur, results_data: List[dict]) -> int:
    """Bulk insert descriptive results for plots."""
    if not results_data:
        return 0

    json_data = json.dumps(results_data)
    cur.execute("SELECT core.etl_bulk_insert_desc_plot_results(%s)", (json_data,))
    return cur.fetchone()[0]


def bulk_insert_text_plot_results(cur, results_data: List[dict]) -> int:
    """Bulk insert text results for plots."""
    if not results_data:
        return 0

    json_data = json.dumps(results_data)
    cur.execute("SELECT core.etl_bulk_insert_text_plot_results(%s)", (json_data,))
    return cur.fetchone()[0]


def bulk_insert_text_specimen_results(cur, results_data: List[dict]) -> int:
    """Bulk insert text results for specimens."""
    if not results_data:
        return 0

    json_data = json.dumps(results_data)
    cur.execute("SELECT core.etl_bulk_insert_text_specimen_results(%s)", (json_data,))
    return cur.fetchone()[0]


def bulk_insert_desc_specimen_results(cur, results_data: List[dict]) -> int:
    """Bulk insert descriptive results for specimens."""
    if not results_data:
        return 0

    json_data = json.dumps(results_data)
    cur.execute("SELECT core.etl_bulk_insert_desc_specimen_results(%s)", (json_data,))
    return cur.fetchone()[0]


def bulk_insert_phys_chem_plot_results(cur, results_data: List[dict]) -> Tuple[int, int]:
    """Bulk insert physico-chemical results for plots."""
    if not results_data:
        return (0, 0)

    json_data = json.dumps(results_data)
    cur.execute(
        "SELECT inserted_count, skipped_count FROM core.etl_bulk_insert_phys_chem_plot_results(%s)",
        (json_data,)
    )
    result = cur.fetchone()
    return (result[0], result[1]) if result else (0, 0)


def check_spectral_bulk_function_exists(cur) -> bool:
    """Check if the bulk spectral derived insert function exists."""
    try:
        cur.execute("""
            SELECT EXISTS (
                SELECT 1 FROM information_schema.routines
                WHERE routine_schema = 'core'
                AND routine_name = 'etl_bulk_insert_spectral_derived_specimen_results'
            )
        """)
        return cur.fetchone()[0]
    except Exception:
        return False


def bulk_insert_spectral_derived_results(cur, results_data: List[dict]) -> Tuple[int, int]:
    """
    Bulk insert spectral derived results for specimens.

    Returns: (inserted_count, skipped_count)
    """
    if not results_data:
        return (0, 0)

    json_data = json.dumps(results_data)
    cur.execute(
        "SELECT inserted_count, skipped_count FROM core.etl_bulk_insert_spectral_derived_specimen_results(%s)",
        (json_data,)
    )
    result = cur.fetchone()
    return (result[0], result[1]) if result else (0, 0)


def process_data_bulk(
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
    Process field data, soil chemistry data, and spectral data using bulk inserts.

    This is the optimized version that batches operations for better network performance.
    """
    logging.debug('Bulk ETL started for field data')

    # Read config file
    if config_file_path is None:
        config_file_path = os.path.join(os.path.dirname(__file__), "config.json")

    with open(config_file_path) as f:
        config_json = json.load(f)

    mapping_rules = config_json['project']['mapping_rules']
    project_name = config_json['project']['name']

    # Read field data file
    field_data = etl_utils.open_data_file(field_data_file_path)
    if not field_data:
        logging.error('Field data could not be read. Exiting ETL process.')
        return False

    # Read optional data files
    soil_chem_data = None
    if soil_chem_data_file_path:
        soil_chem_data = etl_utils.open_data_file(soil_chem_data_file_path)
        if not soil_chem_data:
            logging.error('Soil chem data could not be read. Exiting ETL process.')
            return False

    spectral_data = None
    if spectral_derived_data_file:
        spectral_data = etl_utils.open_data_file(spectral_derived_data_file)
        if not spectral_data:
            logging.error('Spectral data could not be read. Exiting ETL process.')
            return False

    # Pre-build rule dictionaries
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
        soilchem_rules = {}  # Empty for backwards compat check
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

    # Get column name configurations
    site_config = mapping_rules.get('site', {})
    plot_config = mapping_rules.get('plot', {})
    specimen_config = mapping_rules.get('specimen', {})
    sample_id_column = specimen_config.get('sample_id_column', {}).get('column_name', 'sample_id')
    specimen_code_column = specimen_config.get('code', {}).get('column_name', '')
    specimen_upper_depth_column = specimen_config.get('upper_depth', {}).get('column_name', '')
    specimen_lower_depth_column = specimen_config.get('lower_depth', {}).get('column_name', '')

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
        # Check if bulk functions exist
        if not check_bulk_functions_exist(cur):
            logging.error(
                'Bulk ETL functions not found in database. '
                'Please run migrations/manual/bulk-etl-functions.sql first.'
            )
            return False

        # Check schema support
        has_plot_phys_chem_support = check_plot_phys_chem_support(cur)
        has_text_support = check_text_support(cur)
        has_specimen_desc_support = check_specimen_desc_support(cur)

        if plot_numeric_rules and has_plot_phys_chem_support:
            logging.info('Plot numeric results enabled (v1.7+ schema detected)')
        if (plot_text_rules or specimen_text_rules) and has_text_support:
            logging.info('Text results enabled (text extension detected)')
        if specimen_descriptive_rules and has_specimen_desc_support:
            logging.info('Specimen descriptive results enabled')

        # Handle data deletion options
        if erase:
            erase_all_data(cur)
        elif delete_project:
            delete_project_data(cur, project_name)

        total_records = len(field_data)
        logging.info('Processing %d field records in bulk mode...', total_records)

        # ============================================================
        # PHASE 1: Collect and insert all sites
        # ============================================================
        logging.info('Phase 1: Inserting sites...')
        sites_batch = []
        for idx, row in enumerate(field_data):
            latitude = get_column_value(
                row,
                site_config.get('position', {}).get('latitude', {}).get('column_name')
            )
            longitude = get_column_value(
                row,
                site_config.get('position', {}).get('longitude', {}).get('column_name')
            )

            if latitude and longitude:
                sites_batch.append({
                    'row_index': idx,
                    'latitude': latitude,
                    'longitude': longitude,
                    'site_code': None,
                    'typical_profile': None
                })

        site_id_map = bulk_insert_sites(cur, sites_batch, project_name)
        logging.info('Inserted %d sites', len(site_id_map))

        # ============================================================
        # PHASE 2: Collect and insert all individuals
        # ============================================================
        logging.info('Phase 2: Inserting individuals...')
        individuals_batch = []
        individual_name_col = plot_config.get('plot_individual', {}).get('column_name')

        for row in field_data:
            name = get_column_value(row, individual_name_col)
            if name:
                individuals_batch.append({'name': name})

        individual_id_map = bulk_insert_individuals(cur, individuals_batch)
        logging.info('Inserted %d individuals', len(individual_id_map))

        # ============================================================
        # PHASE 3: Collect and insert all plots
        # ============================================================
        logging.info('Phase 3: Inserting plots...')
        plots_batch = []

        for idx, row in enumerate(field_data):
            site_id = site_id_map.get(idx)
            if not site_id:
                continue

            plot_code = get_column_value(
                row,
                plot_config.get('plot_code', {}).get('column_name')
            )
            if not plot_code:
                continue

            latitude = get_column_value(
                row,
                plot_config.get('position', {}).get('latitude', {}).get('column_name')
            ) or get_column_value(
                row,
                site_config.get('position', {}).get('latitude', {}).get('column_name')
            )
            longitude = get_column_value(
                row,
                plot_config.get('position', {}).get('longitude', {}).get('column_name')
            ) or get_column_value(
                row,
                site_config.get('position', {}).get('longitude', {}).get('column_name')
            )

            plots_batch.append({
                'row_index': idx,
                'plot_code': plot_code,
                'site_id': site_id,
                'altitude': get_column_value(
                    row,
                    site_config.get('position', {}).get('altitude', {}).get('column_name')
                ),
                'time_stamp': get_column_value(
                    row,
                    plot_config.get('time_stamp', {}).get('column_name')
                ),
                'map_sheet_code': None,
                'positional_accuracy': get_column_value(
                    row,
                    plot_config.get('positional_accuracy', {}).get('column_name')
                ),
                'latitude': latitude,
                'longitude': longitude
            })

        plot_id_map = bulk_insert_plots(cur, plots_batch)
        logging.info('Inserted %d plots', len(plot_id_map))

        # Build plot_code to plot_id lookup (normalize whitespace for matching)
        plot_code_to_id = {v[1].strip(): v[0] for v in plot_id_map.values() if v[0] and v[1]}

        # Build plot_code to field data lookup for specimen metadata
        # This is needed because specimen columns (upper_depth, lower_depth, code, lab columns)
        # are in field data, not chemistry data
        plot_code_column = plot_config.get('plot_code', {}).get('column_name')
        plot_code_to_field_data = {}
        for idx, row in enumerate(field_data):
            p_code = get_column_value(row, plot_code_column)
            if p_code:
                plot_code_to_field_data[p_code.strip()] = row

        # ============================================================
        # PHASE 4: Insert plot_individual associations
        # ============================================================
        logging.info('Phase 4: Inserting plot_individual associations...')
        plot_individual_batch = []

        for idx, row in enumerate(field_data):
            plot_info = plot_id_map.get(idx)
            if not plot_info or not plot_info[0]:
                continue

            plot_id = plot_info[0]
            individual_name = get_column_value(row, individual_name_col)
            individual_id = individual_id_map.get(individual_name)

            if individual_id:
                plot_individual_batch.append({
                    'plot_id': plot_id,
                    'individual_id': individual_id
                })

        bulk_insert_plot_individuals(cur, plot_individual_batch)
        logging.info('Inserted %d plot_individual associations', len(plot_individual_batch))

        # ============================================================
        # PHASE 5: Insert plot descriptive results
        # ============================================================
        if descriptive_results_map:
            logging.info('Phase 5: Inserting plot descriptive results...')
            desc_plot_batch = []

            for idx, row in enumerate(field_data):
                plot_info = plot_id_map.get(idx)
                if not plot_info or not plot_info[0]:
                    continue

                plot_id = plot_info[0]
                for key, value in row.items():
                    key_lower = key.lower()
                    if key_lower in descriptive_results_map and value and value != 'NA':
                        desc_plot_batch.append({
                            'plot_id': plot_id,
                            'property_uri': descriptive_results_map[key_lower],
                            'value': str(value)
                        })

            count = bulk_insert_desc_plot_results(cur, desc_plot_batch)
            logging.info('Inserted %d plot descriptive results', count)

        # ============================================================
        # PHASE 6: Insert plot numeric results (v1.7+ schema)
        # ============================================================
        if plot_numeric_rules and has_plot_phys_chem_support:
            logging.info('Phase 6: Inserting plot numeric results...')
            phys_chem_plot_batch = []

            for idx, row in enumerate(field_data):
                plot_info = plot_id_map.get(idx)
                if not plot_info or not plot_info[0]:
                    continue

                plot_id = plot_info[0]
                row_keys_lower = {k.lower(): k for k in row.keys()}

                for column_name, config_details in plot_numeric_rules.items():
                    original_key = row_keys_lower.get(column_name.lower())
                    if original_key:
                        value = row[original_key]
                        if value and etl_utils.is_number(value):
                            phys_chem_plot_batch.append({
                                'plot_id': plot_id,
                                'property_uri': config_details.get('db_property_uri'),
                                'procedure_uri': config_details.get('db_procedure_uri'),
                                'unit_uri': config_details.get('db_unit_uri'),
                                'value': float(value)
                            })

            inserted, skipped = bulk_insert_phys_chem_plot_results(cur, phys_chem_plot_batch)
            logging.info('Inserted %d plot numeric results (%d skipped)', inserted, skipped)

        # ============================================================
        # PHASE 7: Insert plot text results
        # ============================================================
        if plot_text_rules and has_text_support:
            logging.info('Phase 7: Inserting plot text results...')
            text_plot_batch = []

            for idx, row in enumerate(field_data):
                plot_info = plot_id_map.get(idx)
                if not plot_info or not plot_info[0]:
                    continue

                plot_id = plot_info[0]
                row_keys_lower = {k.lower(): k for k in row.keys()}

                for column_name, config_details in plot_text_rules.items():
                    original_key = row_keys_lower.get(column_name.lower())
                    if original_key:
                        value = row[original_key]
                        if value and value != 'NA':
                            text_plot_batch.append({
                                'plot_id': plot_id,
                                'property_uri': config_details.get('db_property_uri'),
                                'value': str(value)
                            })

            count = bulk_insert_text_plot_results(cur, text_plot_batch)
            logging.info('Inserted %d plot text results', count)

        # ============================================================
        # PHASE 8: Process soil chemistry data - specimens and results
        # ============================================================
        if soil_chem_data is not None:
            logging.info('Phase 8: Processing soil chemistry data...')

            # Get organization config for laboratory info
            org_config = specimen_config.get('organization', {})

            if multi_lab_mode:
                # Multi-laboratory mode - creates separate specimens for each laboratory type
                # Map laboratory_type to config key for getting lab name
                lab_type_to_config_key = {
                    'melich3': 'laboratory_melich3',
                    'basicwet': 'laboratory_basic_wet_chem',
                }

                # Process each laboratory type separately
                all_specimen_id_maps = {}  # lab_type -> specimen_id_map
                all_specimen_row_maps = {}  # lab_type -> specimen_row_to_chem_row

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

                    logging.info('Processing laboratory type: %s', lab_type)

                    # Collect specimens for this lab type
                    specimens_batch = []
                    specimen_row_to_chem_row = {}

                    for chem_idx, chem_row in enumerate(soil_chem_data):
                        row_keys_lower = {k.lower(): k for k in chem_row.keys()}

                        # Get plot_code from chemistry data
                        sample_id_key = row_keys_lower.get(sample_id_column.lower())
                        if not sample_id_key:
                            continue
                        plot_code = chem_row[sample_id_key]

                        # Get plot_id (normalize whitespace for matching)
                        plot_id = plot_code_to_id.get(plot_code.strip() if plot_code else None)
                        if not plot_id:
                            continue

                        # Get field data row for specimen metadata (lab, depth, code)
                        # These columns are in field data, not chemistry data
                        field_row = plot_code_to_field_data.get(plot_code.strip() if plot_code else None, {})
                        field_keys_lower = {k.lower(): k for k in field_row.keys()} if field_row else {}

                        # Get laboratory name (try field data first, then chemistry data, then default)
                        laboratory = lab_name_default
                        if lab_name_column:
                            # Try field data first
                            if field_keys_lower:
                                lab_col_key = field_keys_lower.get(lab_name_column.lower())
                                if lab_col_key:
                                    lab_value = field_row.get(lab_col_key)
                                    if lab_value and lab_value != 'NA':
                                        laboratory = lab_value
                            # Fall back to chemistry data if not found in field data
                            if not laboratory or laboratory == 'NA':
                                lab_col_key = row_keys_lower.get(lab_name_column.lower())
                                if lab_col_key:
                                    lab_value = chem_row.get(lab_col_key)
                                    if lab_value and lab_value != 'NA':
                                        laboratory = lab_value

                        # If laboratory is still 'NA' or empty, set to None (specimen without organisation)
                        # This matches Ethiopia's non-bulk ETL behavior where specimens are still
                        # inserted when lab is 'NA', just with organisation_id=NULL
                        if not laboratory or laboratory == 'NA':
                            laboratory = None

                        # Get specimen info from field data (fall back to chemistry data if not found)
                        # This supports both Ethiopia (metadata in field data) and GhaSIS (metadata in chemistry data)
                        specimen_code = None
                        upper_depth = None
                        lower_depth = None

                        if specimen_code_column:
                            # Try field data first, then chemistry data
                            if field_keys_lower:
                                code_key = field_keys_lower.get(specimen_code_column.lower())
                                if code_key:
                                    specimen_code = field_row.get(code_key)
                            if not specimen_code:
                                code_key = row_keys_lower.get(specimen_code_column.lower())
                                if code_key:
                                    specimen_code = chem_row.get(code_key)

                        if specimen_upper_depth_column:
                            # Try field data first, then chemistry data
                            if field_keys_lower:
                                depth_key = field_keys_lower.get(specimen_upper_depth_column.lower())
                                if depth_key and field_row.get(depth_key):
                                    try:
                                        upper_depth = int(float(field_row[depth_key]))
                                    except (ValueError, TypeError):
                                        pass
                            if upper_depth is None:
                                depth_key = row_keys_lower.get(specimen_upper_depth_column.lower())
                                if depth_key and chem_row.get(depth_key):
                                    try:
                                        upper_depth = int(float(chem_row[depth_key]))
                                    except (ValueError, TypeError):
                                        pass

                        if specimen_lower_depth_column:
                            # Try field data first, then chemistry data
                            if field_keys_lower:
                                depth_key = field_keys_lower.get(specimen_lower_depth_column.lower())
                                if depth_key and field_row.get(depth_key):
                                    try:
                                        lower_depth = int(float(field_row[depth_key]))
                                    except (ValueError, TypeError):
                                        pass
                            if lower_depth is None:
                                depth_key = row_keys_lower.get(specimen_lower_depth_column.lower())
                                if depth_key and chem_row.get(depth_key):
                                    try:
                                        lower_depth = int(float(chem_row[depth_key]))
                                    except (ValueError, TypeError):
                                        pass

                        # Check if this row has values for THIS lab type's rules
                        has_values = False
                        for column_name in lab_rules.keys():
                            original_key = row_keys_lower.get(column_name.lower())
                            if original_key:
                                value = chem_row[original_key]
                                if value and etl_utils.is_number(value):
                                    has_values = True
                                    break

                        if not has_values:
                            continue

                        # Use a unique row index for this lab type
                        unique_idx = f"{lab_type}_{chem_idx}"
                        specimens_batch.append({
                            'row_index': unique_idx,
                            'specimen_code': specimen_code,
                            'plot_id': plot_id,
                            'plot_code': plot_code,
                            'upper_depth': upper_depth,
                            'lower_depth': lower_depth,
                            'organisation_name': laboratory
                        })
                        specimen_row_to_chem_row[unique_idx] = chem_row

                    # Insert specimens for this lab type
                    if specimens_batch:
                        logging.info('Inserting %d specimens for %s...', len(specimens_batch), lab_type)
                        specimen_id_map = {}

                        for i in range(0, len(specimens_batch), BATCH_SIZE):
                            batch = specimens_batch[i:i + BATCH_SIZE]
                            result = bulk_insert_specimens(cur, batch)
                            specimen_id_map.update(result)

                        logging.info('Inserted %d specimens for %s', len(specimen_id_map), lab_type)

                        all_specimen_id_maps[lab_type] = specimen_id_map
                        all_specimen_row_maps[lab_type] = specimen_row_to_chem_row

                        # Insert phys_chem results for this lab type
                        phys_chem_batch = []
                        for row_idx, (specimen_id, specimen_code, plot_code) in specimen_id_map.items():
                            if not specimen_id:
                                continue

                            chem_row = specimen_row_to_chem_row.get(row_idx)
                            if not chem_row:
                                continue

                            row_keys_lower = {k.lower(): k for k in chem_row.keys()}

                            for column_name, config_details in lab_rules.items():
                                original_key = row_keys_lower.get(column_name.lower())
                                if original_key:
                                    value = chem_row[original_key]
                                    if value and etl_utils.is_number(value):
                                        phys_chem_batch.append({
                                            'specimen_id': specimen_id,
                                            'property_uri': config_details.get('db_property_uri'),
                                            'procedure_uri': config_details.get('db_procedure_uri'),
                                            'unit_uri': config_details.get('db_unit_uri'),
                                            'value': float(value)
                                        })

                        if phys_chem_batch:
                            logging.info('Inserting %d phys_chem results for %s...', len(phys_chem_batch), lab_type)
                            total_inserted = 0
                            total_skipped = 0

                            for i in range(0, len(phys_chem_batch), BATCH_SIZE):
                                batch = phys_chem_batch[i:i + BATCH_SIZE]
                                inserted, skipped = bulk_insert_phys_chem_results(cur, batch)
                                total_inserted += inserted
                                total_skipped += skipped

                            logging.info('Inserted %d phys_chem results for %s (%d skipped)', total_inserted, lab_type, total_skipped)

                # For multi-lab mode, we don't have a single specimen_id_map for text/desc results
                # These would need to be handled differently if needed
                specimen_id_map = {}
                specimen_row_to_chem_row = {}

            else:
                # Single laboratory mode - one specimen per row with all results
                laboratory = get_config_value(
                    mapping_rules, 'specimen', 'organization', 'laboratory'
                )

                # Collect specimens
                specimens_batch = []
                specimen_row_to_chem_row = {}

                for chem_idx, chem_row in enumerate(soil_chem_data):
                    row_keys_lower = {k.lower(): k for k in chem_row.keys()}

                    # Get plot_code from chemistry data
                    sample_id_key = row_keys_lower.get(sample_id_column.lower())
                    if not sample_id_key:
                        continue
                    plot_code = chem_row[sample_id_key]

                    # Get plot_id (normalize whitespace for matching)
                    plot_id = plot_code_to_id.get(plot_code.strip() if plot_code else None)
                    if not plot_id:
                        continue

                    # Get field data row for specimen metadata (depth, code)
                    # These columns are in field data, not chemistry data
                    field_row = plot_code_to_field_data.get(plot_code.strip() if plot_code else None, {})
                    field_keys_lower = {k.lower(): k for k in field_row.keys()} if field_row else {}

                    # Get specimen info from field data (fall back to chemistry data if not found)
                    specimen_code = None
                    upper_depth = None
                    lower_depth = None

                    if specimen_code_column:
                        # Try field data first, then chemistry data
                        if field_keys_lower:
                            code_key = field_keys_lower.get(specimen_code_column.lower())
                            if code_key:
                                specimen_code = field_row.get(code_key)
                        if not specimen_code:
                            code_key = row_keys_lower.get(specimen_code_column.lower())
                            if code_key:
                                specimen_code = chem_row[code_key]

                    if specimen_upper_depth_column:
                        # Try field data first, then chemistry data
                        if field_keys_lower:
                            depth_key = field_keys_lower.get(specimen_upper_depth_column.lower())
                            if depth_key and field_row.get(depth_key):
                                try:
                                    upper_depth = int(float(field_row[depth_key]))
                                except (ValueError, TypeError):
                                    pass
                        if upper_depth is None:
                            depth_key = row_keys_lower.get(specimen_upper_depth_column.lower())
                            if depth_key and chem_row[depth_key]:
                                try:
                                    upper_depth = int(float(chem_row[depth_key]))
                                except (ValueError, TypeError):
                                    pass

                    if specimen_lower_depth_column:
                        # Try field data first, then chemistry data
                        if field_keys_lower:
                            depth_key = field_keys_lower.get(specimen_lower_depth_column.lower())
                            if depth_key and field_row.get(depth_key):
                                try:
                                    lower_depth = int(float(field_row[depth_key]))
                                except (ValueError, TypeError):
                                    pass
                        if lower_depth is None:
                            depth_key = row_keys_lower.get(specimen_lower_depth_column.lower())
                            if depth_key and chem_row[depth_key]:
                                try:
                                    lower_depth = int(float(chem_row[depth_key]))
                                except (ValueError, TypeError):
                                    pass

                    # Check if this row has any valid values
                    has_values = False

                    # Check numeric (phys_chem) values
                    for column_name in soilchem_rules.keys():
                        original_key = row_keys_lower.get(column_name.lower())
                        if original_key:
                            value = chem_row[original_key]
                            if value and etl_utils.is_number(value):
                                has_values = True
                                break

                    # Check text values if no numeric found
                    if not has_values and specimen_text_rules and has_text_support:
                        for column_name in specimen_text_rules.keys():
                            original_key = row_keys_lower.get(column_name.lower())
                            if original_key:
                                value = chem_row[original_key]
                                if value and value != 'NA' and str(value).strip():
                                    has_values = True
                                    break

                    # Check descriptive values if no other found
                    if not has_values and specimen_descriptive_rules and has_specimen_desc_support:
                        for column_name in specimen_descriptive_rules.keys():
                            original_key = row_keys_lower.get(column_name.lower())
                            if original_key:
                                value = chem_row[original_key]
                                if value and value != 'NA' and str(value).strip():
                                    has_values = True
                                    break

                    if not has_values:
                        continue

                    specimens_batch.append({
                        'row_index': chem_idx,
                        'specimen_code': specimen_code,
                        'plot_id': plot_id,
                        'plot_code': plot_code,
                        'upper_depth': upper_depth,
                        'lower_depth': lower_depth,
                        'organisation_name': laboratory
                    })
                    specimen_row_to_chem_row[chem_idx] = chem_row

                # Insert specimens in batches
                logging.info('Inserting %d specimens...', len(specimens_batch))
                specimen_id_map = {}

                for i in range(0, len(specimens_batch), BATCH_SIZE):
                    batch = specimens_batch[i:i + BATCH_SIZE]
                    result = bulk_insert_specimens(cur, batch)
                    specimen_id_map.update(result)
                    logging.debug('Inserted specimen batch %d-%d', i, i + len(batch))

                logging.info('Inserted %d specimens', len(specimen_id_map))

                # Collect physico-chemical results
                logging.info('Collecting physico-chemical results...')
                phys_chem_batch = []

                for row_idx, (specimen_id, specimen_code, plot_code) in specimen_id_map.items():
                    if not specimen_id:
                        continue

                    chem_row = specimen_row_to_chem_row.get(row_idx)
                    if not chem_row:
                        continue

                    row_keys_lower = {k.lower(): k for k in chem_row.keys()}

                    for column_name, config_details in soilchem_rules.items():
                        original_key = row_keys_lower.get(column_name.lower())
                        if original_key:
                            value = chem_row[original_key]
                            if value and etl_utils.is_number(value):
                                phys_chem_batch.append({
                                    'specimen_id': specimen_id,
                                    'property_uri': config_details.get('db_property_uri'),
                                    'procedure_uri': config_details.get('db_procedure_uri'),
                                    'unit_uri': config_details.get('db_unit_uri'),
                                    'value': float(value)
                                })

                # Insert results in batches
                logging.info('Inserting %d physico-chemical results...', len(phys_chem_batch))
                total_inserted = 0
                total_skipped = 0

                for i in range(0, len(phys_chem_batch), BATCH_SIZE):
                    batch = phys_chem_batch[i:i + BATCH_SIZE]
                    inserted, skipped = bulk_insert_phys_chem_results(cur, batch)
                    total_inserted += inserted
                    total_skipped += skipped
                    logging.debug('Inserted result batch %d-%d', i, i + len(batch))

                logging.info('Inserted %d physico-chemical results (%d skipped)', total_inserted, total_skipped)

            # Insert specimen text results if supported (single-lab mode only for now)
            if not multi_lab_mode and specimen_text_rules and has_text_support and specimen_id_map:
                logging.info('Inserting specimen text results...')
                text_specimen_batch = []

                for row_idx, (specimen_id, specimen_code, plot_code) in specimen_id_map.items():
                    if not specimen_id:
                        continue

                    chem_row = specimen_row_to_chem_row.get(row_idx)
                    if not chem_row:
                        continue

                    row_keys_lower = {k.lower(): k for k in chem_row.keys()}

                    for column_name, config_details in specimen_text_rules.items():
                        original_key = row_keys_lower.get(column_name.lower())
                        if original_key:
                            value = chem_row[original_key]
                            if value and value != 'NA' and str(value).strip():
                                text_specimen_batch.append({
                                    'specimen_id': specimen_id,
                                    'property_uri': config_details.get('db_property_uri'),
                                    'value': str(value)
                                })

                count = bulk_insert_text_specimen_results(cur, text_specimen_batch)
                logging.info('Inserted %d specimen text results', count)

            # Insert specimen descriptive results if supported (single-lab mode only for now)
            if not multi_lab_mode and specimen_descriptive_rules and has_specimen_desc_support and specimen_id_map:
                logging.info('Inserting specimen descriptive results...')
                desc_specimen_batch = []

                for row_idx, (specimen_id, specimen_code, plot_code) in specimen_id_map.items():
                    if not specimen_id:
                        continue

                    chem_row = specimen_row_to_chem_row.get(row_idx)
                    if not chem_row:
                        continue

                    row_keys_lower = {k.lower(): k for k in chem_row.keys()}

                    for column_name, db_uri in specimen_descriptive_rules.items():
                        original_key = row_keys_lower.get(column_name)
                        if original_key:
                            value = chem_row[original_key]
                            if value and value != 'NA' and str(value).strip():
                                desc_specimen_batch.append({
                                    'specimen_id': specimen_id,
                                    'property_uri': db_uri,
                                    'value': str(value)
                                })

                count = bulk_insert_desc_specimen_results(cur, desc_specimen_batch)
                logging.info('Inserted %d specimen descriptive results', count)

        # ============================================================
        # PHASE 9: Process spectral derived data
        # ============================================================
        if spectral_data is not None and spectral_rules:
            # Check if the spectral bulk function is available
            if not check_spectral_bulk_function_exists(cur):
                logging.warning(
                    'Spectral bulk insert function not found. '
                    'Please run spectral_extension.sql and current.sql migrations. '
                    'Skipping spectral data processing.'
                )
            else:
                logging.info('Phase 9: Processing spectral derived data...')

                # Get spectral laboratory name from config
                spectral_org_config = specimen_config.get('organization', {}).get('laboratory_spectral', {})
                spectral_lab_name = spectral_org_config.get('name', '')

                # Build spectral rules with model info
                spectral_results_config = mapping_rules.get("specimen", {}).get("spectra_derived_results", [])

                # Create specimens for spectral data and collect results
                spectral_specimens_batch = []
                spectral_row_to_data = {}

                for spec_idx, spec_row in enumerate(spectral_data):
                    spec_row_keys_lower = {k.lower(): k for k in spec_row.keys()}

                    # Get plot_code from spectral data (use sample_id_column)
                    sample_id_key = spec_row_keys_lower.get(sample_id_column.lower())
                    if not sample_id_key:
                        continue
                    plot_code = spec_row[sample_id_key]

                    # Get plot_id
                    plot_id = plot_code_to_id.get(plot_code.strip() if plot_code else None)
                    if not plot_id:
                        continue

                    # Get field data row for specimen metadata
                    field_row = plot_code_to_field_data.get(plot_code.strip() if plot_code else None, {})
                    field_keys_lower = {k.lower(): k for k in field_row.keys()} if field_row else {}

                    # Get specimen info from field data
                    specimen_code = None
                    upper_depth = None
                    lower_depth = None

                    if specimen_code_column:
                        if field_keys_lower:
                            code_key = field_keys_lower.get(specimen_code_column.lower())
                            if code_key:
                                specimen_code = field_row.get(code_key)
                        if not specimen_code:
                            code_key = spec_row_keys_lower.get(specimen_code_column.lower())
                            if code_key:
                                specimen_code = spec_row.get(code_key)

                    if specimen_upper_depth_column:
                        if field_keys_lower:
                            depth_key = field_keys_lower.get(specimen_upper_depth_column.lower())
                            if depth_key and field_row.get(depth_key):
                                try:
                                    upper_depth = int(float(field_row[depth_key]))
                                except (ValueError, TypeError):
                                    pass
                        if upper_depth is None:
                            depth_key = spec_row_keys_lower.get(specimen_upper_depth_column.lower())
                            if depth_key and spec_row.get(depth_key):
                                try:
                                    upper_depth = int(float(spec_row[depth_key]))
                                except (ValueError, TypeError):
                                    pass

                    if specimen_lower_depth_column:
                        if field_keys_lower:
                            depth_key = field_keys_lower.get(specimen_lower_depth_column.lower())
                            if depth_key and field_row.get(depth_key):
                                try:
                                    lower_depth = int(float(field_row[depth_key]))
                                except (ValueError, TypeError):
                                    pass
                        if lower_depth is None:
                            depth_key = spec_row_keys_lower.get(specimen_lower_depth_column.lower())
                            if depth_key and spec_row.get(depth_key):
                                try:
                                    lower_depth = int(float(spec_row[depth_key]))
                                except (ValueError, TypeError):
                                    pass

                    # Check if this row has any spectral values
                    has_values = False
                    for column_name in spectral_rules.keys():
                        original_key = spec_row_keys_lower.get(column_name.lower())
                        if original_key:
                            value = spec_row[original_key]
                            if value and etl_utils.is_number(value):
                                has_values = True
                                break

                    if not has_values:
                        continue

                    unique_idx = f"spectral_{spec_idx}"
                    spectral_specimens_batch.append({
                        'row_index': unique_idx,
                        'specimen_code': specimen_code,
                        'plot_id': plot_id,
                        'plot_code': plot_code,
                        'upper_depth': upper_depth,
                        'lower_depth': lower_depth,
                        'organisation_name': spectral_lab_name if spectral_lab_name else None
                    })
                    spectral_row_to_data[unique_idx] = spec_row

                # Insert spectral specimens in batches
                if spectral_specimens_batch:
                    logging.info('Inserting %d specimens for spectral data...', len(spectral_specimens_batch))
                    spectral_specimen_id_map = {}

                    for i in range(0, len(spectral_specimens_batch), BATCH_SIZE):
                        batch = spectral_specimens_batch[i:i + BATCH_SIZE]
                        result = bulk_insert_specimens(cur, batch)
                        spectral_specimen_id_map.update(result)

                    logging.info('Inserted %d specimens for spectral data', len(spectral_specimen_id_map))

                    # Collect spectral derived results
                    spectral_results_batch = []

                    for row_idx, (specimen_id, specimen_code, plot_code) in spectral_specimen_id_map.items():
                        if not specimen_id:
                            continue

                        spec_row = spectral_row_to_data.get(row_idx)
                        if not spec_row:
                            continue

                        spec_row_keys_lower = {k.lower(): k for k in spec_row.keys()}

                        for config_item in spectral_results_config:
                            column_name = config_item.get('column_name', '')
                            original_key = spec_row_keys_lower.get(column_name.lower())
                            if original_key:
                                value = spec_row[original_key]
                                if value and etl_utils.is_number(value):
                                    spectral_results_batch.append({
                                        'specimen_id': specimen_id,
                                        'property_uri': config_item.get('db_property_uri'),
                                        'procedure_uri': config_item.get('db_procedure_uri'),
                                        'unit_uri': config_item.get('db_unit_uri'),
                                        'model': config_item.get('model', ''),
                                        'organisation_name': spectral_lab_name,
                                        'value': float(value)
                                    })

                    # Insert spectral results in batches
                    if spectral_results_batch:
                        logging.info('Inserting %d spectral derived results...', len(spectral_results_batch))
                        total_inserted = 0
                        total_skipped = 0

                        for i in range(0, len(spectral_results_batch), BATCH_SIZE):
                            batch = spectral_results_batch[i:i + BATCH_SIZE]
                            inserted, skipped = bulk_insert_spectral_derived_results(cur, batch)
                            total_inserted += inserted
                            total_skipped += skipped

                        logging.info('Inserted %d spectral derived results (%d skipped)', total_inserted, total_skipped)

        # ============================================================
        # PHASE 10: Run bridge synchronization (if available)
        # ============================================================
        run_bridge_if_available(cur)

        conn.commit()
        logging.info('Bulk ETL process successfully finished.')
        return True

    except Exception as e:
        logging.error('Bulk ETL process failed: %s', e)
        conn.rollback()
        raise
    finally:
        conn.close()


def parse_arguments(argv: list) -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Bulk ETL tool for ISO 28258 soil databases - optimized for network performance.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
  # Show version
  %(prog)s --version

Examples:
  # Import field data and soil chemistry data (bulk mode)
  %(prog)s -u postgres -d mydb -H localhost -p password \\
    -F field_data.csv -C soil_chem.csv

  # Delete this project's data before import
  %(prog)s -u postgres -d mydb -H localhost -p password --delete-project \\
    -F field_data.csv -C soil_chem.csv

NOTE: Before using this tool, you must install the bulk ETL functions:
  psql -d mydb -f migrations/manual/bulk-etl-functions.sql
        '''
    )

    parser.add_argument(
        '--version',
        action='version',
        version=f'%(prog)s {get_version()}'
    )

    # Database connection arguments
    db_group = parser.add_argument_group('Database Connection')
    db_group.add_argument('-u', '--user', required=True, help='Database username')
    db_group.add_argument('-d', '--dbname', required=True, help='Database name')
    db_group.add_argument('-H', '--host', required=True, help='Database host')
    db_group.add_argument('-p', '--password', required=True, help='Database password')
    db_group.add_argument('-P', '--port', default='5432', help='Database port (default: 5432)')
    db_group.add_argument('-m', '--sslmode', default='require', help='SSL mode (default: require)')

    # Data file arguments
    data_group = parser.add_argument_group('Data Files')
    data_group.add_argument('-c', '--config', dest='config_file',
                           help='Path to config JSON file (default: config.json in etl directory)')
    data_group.add_argument('-F', '--field-data', required=True, dest='field_data',
                           help='Path to field data CSV file (required)')
    data_group.add_argument('-C', '--soil-chem-data', dest='soil_chem_data',
                           help='Path to soil chemistry data CSV file')
    data_group.add_argument('-S', '--spectral-data', dest='spectral_data',
                           help='Path to spectral derived data CSV file')

    # Processing options
    options_group = parser.add_argument_group('Options')
    options_group.add_argument('--delete-project', action='store_true', dest='delete_project',
                              help='Delete this project\'s data before importing')
    options_group.add_argument('--erase', action='store_true',
                              help='Erase ALL data from all projects before importing (DESTRUCTIVE!)')
    options_group.add_argument('--yes-i-am-sure', action='store_true', dest='yes_i_am_sure',
                              help='Required confirmation flag for --erase')
    options_group.add_argument('-l', '--log-level', dest='log_level', default='INFO',
                              choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
                              help='Log level (default: INFO)')

    args = parser.parse_args(argv[1:])

    # Validate arguments
    if not args.soil_chem_data and not args.spectral_data:
        parser.error('At least one of --soil-chem-data (-C) or --spectral-data (-S) is required')

    if args.erase and not args.yes_i_am_sure:
        parser.error('--erase requires --yes-i-am-sure flag to confirm destructive operation')

    if args.delete_project and args.erase:
        parser.error('Cannot use both --delete-project and --erase. Choose one.')

    return args


def main(argv: list) -> int:
    """Main entry point for the bulk ETL tool."""
    args = parse_arguments(argv)

    logging.basicConfig(
        format='%(levelname)s: %(message)s',
        level=getattr(logging, args.log_level)
    )

    logging.info('ISO 28258 ETL v%s', get_version())

    data_types = ['field data']
    if args.soil_chem_data:
        data_types.append('soil chemistry data')
    if args.spectral_data:
        data_types.append('spectral data')
    logging.info('Processing %s (BULK MODE)', ', '.join(data_types))

    if args.delete_project:
        logging.info('Will delete existing project data before import')
    if args.erase:
        logging.warning('Will ERASE ALL DATA before import')

    success = process_data_bulk(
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
