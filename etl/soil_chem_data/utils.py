import os
import psycopg2
import logging
import csv

def insert_soil_chem_result(cur, specimen_id, db_property_uri, db_procedure_uri, db_unit_uri, value):
    """
    This function inserts soil data into the database.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        specimen_id (text): The specimen id
        db_property_uri (text): The property uri
        db_procedure_uri (text): The procedure uri
        db_unit_uri (text): The unit uri
        value (text): The value to insert

    Returns:
        bool: True if the data was successfully inserted, False otherwise
    """


    sql_insert_result_phys_chem_specimen = """
        SELECT result_phys_chem_specimen_id from core.etl_insert_result_phys_chem_specimen(
        (select observation_phys_chem_specimen_id from core.observation_phys_chem_specimen
                where property_phys_chem_id= (select property_phys_chem_id
                                                from core.property_phys_chem
                                                where uri ilike '%%' || %s)
                    and procedure_phys_chem_id=(select procedure_phys_chem_id
                                                    from core.procedure_phys_chem
                                                    where uri ilike '%%' || %s)
                    and unit_of_measure_id=(select unit_of_measure_id
                                                from core.unit_of_measure
                                                where uri ilike '%%' || %s)
                    ),
        %s,
        (select organisation_id from core.specimen where specimen_id = %s),
        %s);
    """


    try:
        # Use savepoint to allow recovery from constraint violations
        cur.execute("SAVEPOINT insert_result")
        cur.execute(sql_insert_result_phys_chem_specimen, (db_property_uri, db_procedure_uri, db_unit_uri, specimen_id, specimen_id, value))
        inserted_result_phys_chem_specimen = cur.fetchone()[0]
        cur.execute("RELEASE SAVEPOINT insert_result")
        return inserted_result_phys_chem_specimen
    except psycopg2.errors.RaiseException as err:
        # Value outside admissible bounds - log and skip
        logging.warning('Skipping result: value %s for property %s outside bounds', value, db_property_uri)
        cur.execute("ROLLBACK TO SAVEPOINT insert_result")
        return None
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to insert wetchem data. ", err)
