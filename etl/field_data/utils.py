import os, json
import psycopg2
import logging

def truncate_tables(cur):
    """This function truncates (deletes records) of sampling units (plot, psu, ssu, tsu) and observational tables.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
    """

    sql = """
    TRUNCATE TABLE core.site, core.site_project, core.element, core.specimen, core.profile, core.plot, core.plot_individual,
        core.result_desc_specimen, core.result_desc_plot, core.result_desc_profile, core.result_phys_chem_specimen,
        core.result_phys_chem_specimen, core.result_spectral_derived_specimen
        RESTART IDENTITY CASCADE;
        """
    try:
        cur.execute(sql)
        #print(cur.statusmessage)
        logging.debug('Main field tables successfully truncated.')
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to truncate field tables. ", err)

def insert_individual(cur,name, email=None):
    """Function that inserts an Individual into the database.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        name:
        email:
    """
    #print(name, email)
    sql = """
        SELECT individual_id FROM core.etl_insert_individual(%s, %s);
    """
    # logging.debug(sql)
    try:
        cur.execute(sql,(name, email))
        inserted_individual_id=cur.fetchone()[0]
        logging.debug('Individual: %s with id %s successfully inserted.', name, inserted_individual_id)
        return inserted_individual_id
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to insert an Individual. ", err)

def insert_address(cur,street_address,country_iso):
    """Function that inserts an address into the database.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        street_address:
        country_iso:
    """
    #print(street_address)
    sql = """
        SELECT * FROM core.etl_insert_address(%s,%s);
    """
    #print(sql)
    try:
        cur.execute(sql, (street_address,country_iso))
        inserted_address_id=cur.fetchone()[3]
        logging.debug('Address: with id %s successfully inserted.', inserted_address_id)
        return inserted_address_id
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to insert an Address. ", err)



def insert_site(cur, project_name, latitude, longitude, site_code=None, typical_profile=None):
    """Function that inserts a site into the database and at the same time inserts the site project.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        project_name:
        site_code:
        typical_profile:
        latitude:
        longitude:

    """
    sql = """
        SELECT site_id, project_id
        from core.etl_insert_site_project(
                    (SELECT site_id FROM core.etl_insert_site(%s, %s, %s, %s)),
                    (SELECT project_id FROM core.project where name ilike %s)
                    );
    """
    # logging.debug(sql)
    try:
        cur.execute(sql,(site_code, typical_profile, latitude, longitude, project_name))
        inserted_site_id=cur.fetchone()[0] #site_id
        logging.debug('site with id %s successfully inserted.', inserted_site_id)
        return inserted_site_id
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to insert a site and its respective project. ", err)


def insert_plot(cur, plot_code, site_id, plot_altitude, plot_timestamp, plot_position_accuracy, plot_latitude, plot_longitude, map_sheet_code=None):
    """Function that inserts a plot into the database.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        plot_code:
        site_id:
        plot_altitude:
        plot_timestamp:
        plot_position_accuracy:
        plot_latitude:
        plot_longitude:
        map_sheet_code:
    """
    sql = """
        SELECT plot_id FROM core.etl_insert_plot(%s, %s, %s, %s, %s, %s, %s, %s);
    """
    try:
        cur.execute(sql, (plot_code, site_id, plot_altitude, plot_timestamp, map_sheet_code, plot_position_accuracy, plot_latitude, plot_longitude))
        inserted_plot_id = cur.fetchone()[0]
        logging.debug('Plot with id %s successfully inserted.', inserted_plot_id)
        return inserted_plot_id
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to insert a plot. ", err)


def insert_plot_individual(cur, plot_id, individual_id):
    """Function that inserts a plot individual into the database.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        plot_id:
        individual_id:
    """
    sql = """
        SELECT * FROM core.etl_insert_plot_individual(%s, %s);
    """
    #print(sql)
    try:
        cur.execute(sql, (plot_id, individual_id))
        logging.debug('Plot Individual: Successfully inserted.')
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to insert a plot individual. ", err)


def insert_desc_plot(cur, plot_id,prop,value):
    """Function that inserts a descriptive results for the Plot feature of interest.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        plot_id (text): plot id
        prop (text): Property database name
        value (text): Value to insert
    """
    if value is not None: # only insert if we have a value
        sql = """
            SELECT * from core.etl_insert_result_desc_plot(%s, %s, %s);
        """
        # print(sql)
        try:
            cur.execute(sql,(plot_id,prop,value))
            #print(cur.statusmessage)
            logging.debug('Plot descriptive result successfully inserted. %s %s %s', plot_id,prop,value)
        except psycopg2.Error as err:
            raise SystemExit("An exception occurred trying to insert a plot descriptive result. ", err)


def insert_phys_chem_plot(cur, plot_id, db_property_uri, db_procedure_uri, db_unit_uri, value):
    """
    Insert a physico-chemical result for a Plot feature of interest.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        plot_id (int): The plot id
        db_property_uri (text): The property uri (partial match)
        db_procedure_uri (text): The procedure uri (partial match)
        db_unit_uri (text): The unit uri (partial match)
        value (numeric): The value to insert

    Returns:
        int: The result_phys_chem_plot_id if successful, None otherwise
    """
    sql = """
        SELECT result_phys_chem_plot_id FROM core.etl_insert_result_phys_chem_plot(
            (SELECT observation_phys_chem_plot_id FROM core.observation_phys_chem_plot
                WHERE property_phys_chem_id = (SELECT property_phys_chem_id
                                               FROM core.property_phys_chem
                                               WHERE uri ILIKE '%%' || %s)
                  AND procedure_phys_chem_id = (SELECT procedure_phys_chem_id
                                                FROM core.procedure_phys_chem
                                                WHERE uri ILIKE '%%' || %s)
                  AND unit_of_measure_id = (SELECT unit_of_measure_id
                                            FROM core.unit_of_measure
                                            WHERE uri ILIKE '%%' || %s)
            ),
            %s,
            NULL,
            %s
        );
    """
    try:
        cur.execute("SAVEPOINT insert_phys_chem_plot")
        cur.execute(sql, (db_property_uri, db_procedure_uri, db_unit_uri, plot_id, value))
        result = cur.fetchone()
        inserted_id = result[0] if result else None
        cur.execute("RELEASE SAVEPOINT insert_phys_chem_plot")
        if inserted_id:
            logging.debug('Plot phys_chem result %s successfully inserted for plot %s', inserted_id, plot_id)
        return inserted_id
    except psycopg2.errors.RaiseException as err:
        logging.warning('Skipping plot result: value %s for property %s outside bounds', value, db_property_uri)
        cur.execute("ROLLBACK TO SAVEPOINT insert_phys_chem_plot")
        return None
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to insert a plot phys_chem result. ", err)


def insert_specimen(cur,plot_id=None,organization_name=None, specimen_code=None, upper_depth=None,lower_depth=None,specimen_prep_process_id=None):

    """Function that inserts a Specimen into the database.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        plot_id:
        specimen_code:
        upper_depth:
        lower_depth:
        organization_name:
        specimen_prep_process_id:
    """
    # print(organization_id)
    sql = """
        SELECT specimen_id from core.etl_insert_specimen(%s,%s,%s,%s,(SELECT organisation_id FROM metadata.organisation WHERE name ILIKE '%%' || %s || '%%'),%s);
    """
    #print(sql)
    try:
        logging.debug('Inserting specimen with data: %s, %s, %s, %s, %s, %s', specimen_code, plot_id, upper_depth, lower_depth, organization_name, specimen_prep_process_id)
        cur.execute(sql,(specimen_code,plot_id,upper_depth,lower_depth,organization_name,specimen_prep_process_id))
        inserted_specimen_id=cur.fetchone()[0]
        if inserted_specimen_id is None:
            logging.error('Insert failed for specimen: with data: %s, %s, %s, %s, %s, %s', specimen_code, plot_id, upper_depth, lower_depth, organization_name, specimen_prep_process_id)
            return False
        logging.debug('specimen: %s successfully inserted.', inserted_specimen_id)
        return inserted_specimen_id
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to insert an specimen. ", err)


def insert_text_plot(cur, plot_id, db_property_uri, value):
    """
    Insert a free text result for a Plot feature of interest.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        plot_id (int): The plot id
        db_property_uri (text): The property uri (partial match)
        value (text): The text value to insert

    Returns:
        int: The result_text_plot_id if successful, None otherwise
    """
    if value is None or value == '' or value == 'NA':
        return None

    sql = """
        SELECT result_text_plot_id FROM core.etl_insert_result_text_plot(%s, %s, %s);
    """
    try:
        cur.execute(sql, (plot_id, db_property_uri, value))
        result = cur.fetchone()
        inserted_id = result[0] if result else None
        if inserted_id:
            logging.debug('Plot text result %s successfully inserted for plot %s', inserted_id, plot_id)
        else:
            logging.debug('Plot text result not inserted (observation not found or duplicate) for plot %s, property %s', plot_id, db_property_uri)
        return inserted_id
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to insert a plot text result. ", err)


def insert_text_specimen(cur, specimen_id, db_property_uri, value):
    """
    Insert a free text result for a Specimen feature of interest.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        specimen_id (int): The specimen id
        db_property_uri (text): The property uri (partial match)
        value (text): The text value to insert

    Returns:
        int: The result_text_specimen_id if successful, None otherwise
    """
    if value is None or value == '' or value == 'NA':
        return None

    sql = """
        SELECT result_text_specimen_id FROM core.etl_insert_result_text_specimen(%s, %s, %s);
    """
    try:
        cur.execute(sql, (specimen_id, db_property_uri, value))
        result = cur.fetchone()
        inserted_id = result[0] if result else None
        if inserted_id:
            logging.debug('Specimen text result %s successfully inserted for specimen %s', inserted_id, specimen_id)
        else:
            logging.debug('Specimen text result not inserted (observation not found or duplicate) for specimen %s, property %s', specimen_id, db_property_uri)
        return inserted_id
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to insert a specimen text result. ", err)


def insert_desc_specimen(cur, specimen_id, property_uri, thesaurus_label):
    """
    Insert a descriptive result for a Specimen feature of interest.
    Uses URI matching for property and label matching for thesaurus lookup.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        specimen_id (int): The specimen id
        property_uri (text): The property URI (partial match)
        thesaurus_label (text): The thesaurus value label (case-insensitive match)

    Returns:
        int: The result_desc_specimen_id if successful, None otherwise
    """
    if thesaurus_label is None or thesaurus_label == '' or thesaurus_label == 'NA':
        return None

    sql = """
        SELECT result_desc_specimen_id FROM core.etl_insert_result_desc_specimen(%s, %s, %s);
    """
    try:
        cur.execute(sql, (specimen_id, property_uri, thesaurus_label))
        result = cur.fetchone()
        inserted_id = result[0] if result else None
        if inserted_id:
            logging.debug('Specimen descriptive result %s successfully inserted for specimen %s', inserted_id, specimen_id)
        else:
            logging.debug('Specimen descriptive result not inserted (observation not found or duplicate) for specimen %s, property %s, value %s', specimen_id, property_uri, thesaurus_label)
        return inserted_id
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to insert a specimen descriptive result. ", err)


def insert_desc_element(cur, element_id, property_uri, thesaurus_label):
    """
    Insert a descriptive result for an Element feature of interest.
    Uses URI matching for property and label matching for thesaurus lookup.

    Args:
        cur (psycopg2.extensions.cursor): psycopg2 cursor object
        element_id (int): The element id
        property_uri (text): The property URI (partial match)
        thesaurus_label (text): The thesaurus value label (case-insensitive match)

    Returns:
        int: The result_desc_element_id if successful, None otherwise
    """
    if thesaurus_label is None or thesaurus_label == '' or thesaurus_label == 'NA':
        return None

    sql = """
        SELECT result_desc_element_id FROM core.etl_insert_result_desc_element(%s, %s, %s);
    """
    try:
        cur.execute(sql, (element_id, property_uri, thesaurus_label))
        result = cur.fetchone()
        inserted_id = result[0] if result else None
        if inserted_id:
            logging.debug('Element descriptive result %s successfully inserted for element %s', inserted_id, element_id)
        else:
            logging.debug('Element descriptive result not inserted (observation not found or duplicate) for element %s, property %s, value %s', element_id, property_uri, thesaurus_label)
        return inserted_id
    except psycopg2.Error as err:
        raise SystemExit("An exception occurred trying to insert an element descriptive result. ", err)
