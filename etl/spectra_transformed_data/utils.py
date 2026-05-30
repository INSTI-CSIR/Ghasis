import os
import psycopg2
import logging
import csv


def insert_spectral_derived_result(cur, specimen_id, db_property_uri, db_procedure_uri, db_unit_uri, model, org_name, value):
    """
    This function inserts spectral derived into the database.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        specimen_id (integer): The specimen id
        db_property_uri (text): The property uri
        db_procedure_uri (text): The procedure uri
        db_unit_uri (text): The unit uri
        model(text): The model name
        org_name(text): The laboratory name
        value (numeric): The value to insert

    Returns:
        bool: True if the data was successfully inserted, False otherwise
    """

    sql_insert_result_spectral_derived_specimen = """
    SELECT result_spectral_derived_specimen_id from core.etl_insert_result_spectral_derived_specimen(
    (
    WITH ob_phychem_id AS (
    SELECT observation_phys_chem_specimen_id
    FROM core.observation_phys_chem_specimen
    WHERE property_phys_chem_id = (
        SELECT property_phys_chem_id
        FROM core.property_phys_chem
        WHERE uri ILIKE '%%' || %s
    )
    AND procedure_phys_chem_id = (
        SELECT procedure_phys_chem_id
        FROM core.procedure_phys_chem
        WHERE uri ILIKE '%%' || %s
    )
    AND unit_of_measure_id = (
        SELECT unit_of_measure_id
        FROM core.unit_of_measure
        WHERE uri ILIKE '%%' || %s
    )
    ),
    model_id AS (
        SELECT model_spectral_id
        FROM core.model_spectral
        WHERE name ILIKE '%%' || %s || '%%'
        LIMIT 1
    ),
    ob_derived_id AS (
        SELECT observation_spectral_derived_specimen_id
        FROM core.observation_spectral_derived_specimen
        WHERE model_spectral_id IN (SELECT model_spectral_id FROM model_id)
        AND observation_phys_chem_specimen_id IN (SELECT observation_phys_chem_specimen_id FROM ob_phychem_id)
    )
    SELECT observation_spectral_derived_specimen_id FROM ob_derived_id
    ),
    %s,
    (SELECT organisation_id FROM metadata.organisation WHERE name ILIKE '%%' || %s || '%%'),
    null,
    %s
    );
    """

    try:
        # logging.info(sql_insert_result_spectral_derived_specimen, {'prop': db_property_uri, 'proc': db_procedure_uri, 'unit': db_unit_uri, 'mod': model, 'specid': specimen_id, 'val': value, 'org': org_name, 'respecid': None})
        # sql_string = cur.mogrify(sql_insert_result_spectral_derived_specimen, (db_property_uri, db_procedure_uri, db_unit_uri, model, specimen_id, org_name, value)).decode('utf-8')
        # logging.info(sql_string)
        # cur.execute(sql_string)
        cur.execute(sql_insert_result_spectral_derived_specimen, (db_property_uri, db_procedure_uri, db_unit_uri, model, specimen_id, org_name, value))
        inserted_result_spectral_derived_specimen=cur.fetchone()[0]
        return inserted_result_spectral_derived_specimen
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to insert spectral data. ", err)
