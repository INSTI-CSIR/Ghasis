import os
import logging
import csv


def open_data_file(filepath):
    # Check if the file exists
    if not os.path.exists(filepath):
        logging.error('Data file %s does not exist. Please verify the file path.', filepath)
        return None

    # Check if the file is a CSV
    if not filepath.endswith(".csv"):
        logging.error('Data file is not a CSV file.')
        return None

    try:
        with open(filepath, mode='r', encoding='utf-8') as csv_file:
            # Read the header and normalize it (strip whitespace and quotes)
            header = [h.strip().strip('"').lower() for h in csv_file.readline().split(',')]
            csv_reader = csv.DictReader(csv_file, delimiter=',', fieldnames=header)
            # Read all rows into a list
            data = [row for row in csv_reader]
            return data

    except csv.Error as e:
        logging.error(f"CSV parsing failed: {e}")
        return None

    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        return None


def search_data(data, search_column, search_value, case_insensitive=True, partial_match=False):
    """
    Searches for rows in the data where the specified column matches the given value.

    Args:
        data (list): The list of dictionaries representing the CSV data.
        search_column (str): The column name to search in.
        search_value (str): The value to search for.
        case_insensitive (bool): Whether the search should be case-insensitive. Default is True.
        partial_match (bool): Whether to allow partial matches. Default is False.

    Returns:
        list: A list of matching rows (dictionaries). Empty list if no matches are found.
    """
    search_value = search_value.strip().lower() if case_insensitive else search_value.strip()
    # Normalize search_column to lowercase since headers are normalized in open_data_file
    search_column_normalized = search_column.lower() if case_insensitive else search_column

    def matches(row):
        raw_value = row.get(search_column_normalized)
        if raw_value is None or raw_value.strip() == '':
            return False
        row_value = raw_value.strip().lower() if case_insensitive else raw_value.strip()
        if partial_match:
            return search_value in row_value
        else:
            return search_value == row_value

    # Use filter to get matching rows
    filtered_data = filter(matches, data)

    # Convert the filter object to a list
    return list(filtered_data)


def is_number(s):
    try:
        float(s)
        return True
    except ValueError:
        return False
