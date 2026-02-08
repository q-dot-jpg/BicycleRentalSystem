"""
database Module

This module contains functions to interact with the SQLite database. It is able
to both read from and write to the database. It includes a function which 
initialises the database, implementing data cleaning procedures which handle 
issues such as invalid or missing data. The SQL queries for creating and
populating tables are laid out seperately as global variables for cleaner code.

Functions:

INITIALISATION
- initialise_database: Initialises database by processing and populating data.

IMPORTING, CLEANING, AND NORMALISING DATA
- read_from_csv: Reads data from a CSV file.
- get_csv_column_data: Reads data from a specific column in a CSV file.
- clean_date: Cleans and formats date strings.
- date_isvalid: Checks if a date string is valid.
- member_isvalid: Validates member IDs in the rental data.
- process_bicycle_data: Cleans and normalises bicycle data.
- process_rental_data: Cleans and normalises the rental data.

INTERACTING WITH DATABASE
- create_database: Creates the SQLite database and necessary tables.
- write_to_table: Writes new data to a specified table in the database.
- read_from_database: Reads data from a specified table in the database.
- update_database_cell: Updates a specific cell in the database.
- insert_database_row: Inserts a new row into a specified table in the database.
- filter_row_fields: Filters a list of dictionaries to include specified fields.
"""

# Date Created: 30/10/24
# Date Last Updated: 10/11/24
# Version: 0.1
# Creator: F434178

# --------------------------------------
# Imports
# --------------------------------------

import sqlite3
from datetime import datetime
import csv
import time

# --------------------------------------
# Initialisation
# --------------------------------------


def initialise_database():
    """
    Initialises the database by reading CSV data, processing it, and populating
    the SQLite database with the normalised and cleaned bicycle and rental data.

    Parameters:
    None

    Returns:
    None
    """
    bicycle_data, bicycle_headers = read_from_csv("Bicycle_Info.txt")
    rental_data, rental_headers = read_from_csv("Rental_History.txt")

    create_database()

    normalised_bicycle_data, normalised_headers = process_bicycle_data(
        bicycle_data, bicycle_headers
    )

    normalised_rental_data = process_rental_data(rental_data)

    write_to_table(normalised_bicycle_data, populate_bicycle_table)
    write_to_table(normalised_rental_data, populate_rental_table)


# --------------------------------------
# Importing, Cleaning, Normalising Data
# --------------------------------------


def read_from_csv(filename):
    """
    Reads all of the information from a given CSV (Comma Separated Values) file.
    Returns this in two lists, one for the headers, and one for the rest of the
    data. This function and its variables have been designed with flexibility
    to read data from both 'Bicycle_Info.txt' and 'Rental_History.txt'

    Parameters:
    filename (str): The name of a CSV file.

    Returns:
    csv_headers (list): A list containing the headers for the csv data
    csv_data (list): A list containing the data for the csv file, with sublists
    for each row of data.

    """
    # Initialises empty lists to store data headers and data respectively
    csv_headers = []
    csv_data = []

    try:
        directory_path = "./data/"
        with open(directory_path + filename, "r") as datafile:
            # Adds line one to headers, then skips to not include it in the data
            csv_headers = next(datafile).strip().split(",")
            for line in datafile:
                line_data = line.strip().split(",")
                csv_data.append(line_data)
        return (csv_data, csv_headers)

    except FileNotFoundError:
        print(f"Error: The file {filename} was not found.")
        return (csv_data, csv_headers)
    except Exception as e:
        print(f"An error occurred: {e}")
        return (csv_data, csv_headers)


def get_csv_column_data(filename, column_name):
    """
    Reads the information from a given CSV file and returns the data from one
    column in list form.

    Parameters:
    filename (str): The name of a text file formatted using the CSV style.
    column_name (str): The name of the column whose data is required

    Returns:
    column_data (list): A list containing the full data for one column in a CSV
    file. Returns None if column doesn't exist or there is an error.
    """
    column_data = []
    directory_path = "./data/"

    try:
        with open(directory_path + filename, "r") as file:
            reader = csv.DictReader(file)
            if column_name in reader.fieldnames:
                for row in reader:
                    column_data.append(row[column_name])
                return column_data
            else:
                print(f"Error: Column '{column_name}' not found in the file.")
                return None
    except FileNotFoundError:
        print(f"Error: The file {filename} was not found.")
        return None


def clean_date(date):
    """
    Cleans any date passed to it by replacing dashes with forward slashes.

    Parameters:
    date (str): A string containing a given date.

    Returns:
    cleaned_date (str): A string containing cleaned date, or None if invalid.
    """
    try:
        if date:
            if "-" in date:
                date = date.replace("-", "/")
            day, month, year = date.split("/")
            cleaned_date = f"{day}/{month}/{year}"
            return cleaned_date
        else:
            return None

    except ValueError:
        print(f"Invalid date format '{date}'. Deleting record.")
        return None


def date_isvalid(date):
    """
    Checks if date passed to it is a valid date.

    Parameters:
    date (str): A string containing a given date.

    Returns:
    bool: returns True if date is valid and False if invalid

    """
    try:
        if date:
            datetime.strptime(date, "%d/%m/%Y")
            return True
    except ValueError:
        # in test cases or if database being initialised
        if __name__ == "__main__":
            print(f"Invalid date format '{date}' Deleting record.")
        return False


def member_isvalid(rental_data):
    """
    Validates member IDs and removes records with unknown members.

    Parameters:
    rental_data (list): A list containing the rental data.

    Returns:
    list: Filtered rental data with only valid members.
    """
    memberID_idx = 3
    members = set(get_csv_column_data("members.txt", "MemberID"))
    valid_rental_data = []

    # Filter out records with invalid members
    for record in rental_data:
        member_id = record[memberID_idx]
        if member_id in members:
            valid_rental_data.append(record)
        else:
            print(f"Member '{member_id}' not known. Deleting record.")

    return valid_rental_data


def process_bicycle_data(bicycle_data, bicycle_headers):
    """
    Cleans and normalises all of the bicycle data taken from the Bicycle_Info
    text file. Takes in the data and it's headers. First normalises the rental
    rate from one column that includes both daily and weekly rates, to a column
    for each rate type. Then cleans the date in the 'purchase date' column
    using the clean_date() function.

    Parameters:
    bicycle_data (list): A list containing the data for the csv file, with
    sublists for each row of data.
    bicycle_headers (list): A list containing the headers for the csv data

    Returns:
    normalised_data (list): A list containing the csv data, with the rental
    rates normalised and purchase dates cleaned.
    updated_headers (list): A list containing the headers for the csv data,
    with columns 'Daily_Rate' and 'Weekly Rate' instead of 'Rental Rate'
    """
    updated_headers = bicycle_headers + ["Daily Rate", "Weekly Rate"]
    normalised_data = []
    purchase_date_idx = 6  # Designates purchase date index

    try:
        # Begin normalising rental rate
        for line in bicycle_data:
            rental_rate = line[4]
            daily_rate = None
            weekly_rate = None

            # Assigns daily and weekly rate
            if ";" in rental_rate:
                daily_rate, weekly_rate = rental_rate.split(";")
            else:
                daily_rate = rental_rate
                weekly_rate = None

            normalised_data.append(
                line[:4] + [daily_rate, weekly_rate] + line[5:]
            )

        # Clean the purchase dates
        for record in normalised_data:
            record[purchase_date_idx] = clean_date(record[purchase_date_idx])

        return normalised_data, updated_headers

    except Exception as e:
        print(f"An unexpected error occurred in processing bicycle data: {e}")
        return None, updated_headers


def process_rental_data(rental_data):
    """
    Cleans all of the rental data taken from the Rental_History text file.
    Takes in the data. First cleans the members with the member_isvalid()
    function, Then cleans the date in the 'Rental Date' and 'Return Date'
    columns using the clean_date() function, and makes sure they are both
    valid with the date_isvalid() function. Then makes sure the rental
    date is not before the return date.

    Parameters:
    rental_data (list): A list containing the data for the csv file, with
    sublists for each row of data.

    Returns:
    normalised_data (list): A list containing the csv data, with the member IDs
    """

    rental_date_idx = 1
    due_date_idx = 2
    normalised_data = []

    rental_data = member_isvalid(rental_data)

    for record in rental_data:

        # Replaces dates with cleaned dates
        record[rental_date_idx] = clean_date(record[rental_date_idx])
        record[due_date_idx] = clean_date(record[due_date_idx])

        # Checks if dates are valid, removes record if not
        if (
            date_isvalid(record[rental_date_idx]) == False
            or date_isvalid(record[due_date_idx]) == False
        ):
            rental_data.remove(record)

    for record in rental_data:

        # Checks rental date is not before return date
        if record[rental_date_idx] and record[due_date_idx]:
            rental_date = datetime.strptime(record[rental_date_idx], "%d/%m/%Y")
            due_date = datetime.strptime(record[due_date_idx], "%d/%m/%Y")
            if rental_date >= due_date:
                print(
                    f"Rental date '{record[rental_date_idx]}' is not "
                    f"before return date '{record[due_date_idx]}'."
                    f" Deleting record"
                )
                rental_data.remove(record)

        # appends all normalised data to normalised_data
        normalised_data.append(record)
    return normalised_data


# --------------------------------------
# Interacting with Database
# --------------------------------------


def create_database():
    """
    Creates an SQLite database with three tables:
    - 'Bicycle_Info' for bicycle data
    - 'Rental_History' for rental history data.
    - 'Damage_History' for any damage data.
    These tables have the necessary column headers, datatypes, and conditions.

    Parameters:
    none

    Returns:
    none
    """

    try:
        with sqlite3.connect("BicycleRental.db") as conn:
            cursor = conn.cursor()
            cursor.execute(create_bicycle_table)
            cursor.execute(create_rental_table)
            cursor.execute(create_damage_table)
            conn.commit()
            print("Table created successfully")
    except sqlite3.Error as e:
        print(f"Database error: {e}")


def write_to_table(new_data, update_table_info):
    """
    Generalised function to write new bicycle/rental data to SQLite database.

    Parameters:
    new_data (list): A list containing possible sublists of each new rental
    transaction and its details, or changed bicycle information.
    update table_info (str): An SQLite3 query to insert data into the relevant
    table.

    Returns:
    none
    """
    try:
        with sqlite3.connect("BicycleRental.db") as conn:
            cursor = conn.cursor()
            cursor.executemany(
                update_table_info,
                new_data,
            )
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    except sqlite3.IntegrityError as e:
        print(f"Integrity error: {e}")


def read_from_database(table_name, column_name=None, data_name=None):
    """
    Reads bicycle / rental data from a table in the SQLite database.
    Fetches all rows if no column_name and data_name are provided, 
    otherwise fetches rows based on the provided condition.

    Parameters:
    table_name (str): Name of the table that data is wanted from
    column_name (str, optional): The column name to filter the rows.
    data_name: (str, optional): The value for the column to filter by.

    Returns:
    row_data (list): A list of dictionaries with the data. If no matching
    row is found, returns ([], None).
    """
    try:
        with sqlite3.connect("BicycleRental.db") as conn:
            cursor = conn.cursor()

            # If a column_name and data_name are provided, filter the query
            if column_name and data_name:
                query = f"SELECT * FROM {table_name} WHERE {column_name} = ?"
                cursor.execute(query, (data_name,))
                query = f"SELECT * FROM {table_name} WHERE {column_name} = ?"
                cursor.execute(query, (data_name,))
            else:
                query = f"SELECT * FROM {table_name}"
                cursor.execute(query)

            rows = cursor.fetchall()

            if rows:
                # First gets column names to get row data, then rowid
                column_names = [name[0] for name in cursor.description]
                row_data = [dict(zip(column_names, row)) for row in rows]
                return row_data
            else:
                if column_name and data_name:
                    print(
                        f"No data found in table '{table_name}' with column"
                        f" '{column_name}' with datatype '{data_name}'\n"
                    )
                else:
                    print(f"No data found in table '{table_name}'.")
                return []

    except sqlite3.OperationalError as e:
        print(f"Database error: {e}")
        return []


def update_database_cell(table_name, conditions, target_column, new_val):
    """
    Updates a cell in the specified table based on the conditions provided.

    Parameters:
    table_name (str): The name of the table to update.
    conditions (dict): A dictionary of column-value pairs to match for the
    WHERE clause.
    target_column (str): The column to update.
    new_val: The new value to set in the target column.

    Returns:
    bool: True if the update was successful, False otherwise.
    """
    try:
        with sqlite3.connect("BicycleRental.db") as conn:
            cursor = conn.cursor()

            # Build the condition string for the WHERE clause
            condition_str_parts = []
            condition_values = []

            # Handles both null values and regular conditions
            for col, val in conditions.items():
                if val is None:
                    condition_str_parts.append(f"{col} IS NULL")
                else:
                    condition_str_parts.append(f"{col} = ?")
                    condition_values.append(val)

            condition_str = " AND ".join(condition_str_parts)

            query = (
                f"UPDATE {table_name} SET {target_column} = ?"
                f" WHERE {condition_str}"
            )
            cursor.execute(query, (new_val, *condition_values))
            conn.commit()
            if cursor.rowcount == 0:
                print(f"No rows found matching conditions = {conditions}.")
                return False
            return True
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return False


def insert_database_row(table_name, row_data):
    """
    Inserts a new row into the specified table in the SQLite database.

    Parameters:
    table_name (str): Name of the table to insert the data into.
    row_data (dict): A dictionary containing the column names as keys and the
    data to insert as values

    Returns:
    int: The auto-incremented ID of the inserted row, or None if the insertion
    was not successful.
    """
    try:
        with sqlite3.connect("BicycleRental.db") as conn:
            cursor = conn.cursor()
            columns = ", ".join(row_data.keys())
            placeholders = ", ".join(["?" for _ in row_data.values()])
            query = (
                f"INSERT INTO {table_name} ({columns})"
                f" VALUES ({placeholders})"
            )
            cursor.execute(query, tuple(row_data.values()))
            conn.commit()
            return cursor.lastrowid
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return None


def filter_row_fields(data, fields):
    """
    Filters the list of dictionaries to only include specified fields.

    Parameters:
    data (list): The list of dictionaries to filter
    fields (list): The list of fields to include in the output

    Returns:
    list: A list of dictionaries containing only the specified fields
    """
    if not fields:
        return data  # Return all data if no fields specified

    # Create a new list of dictionaries, including only the specified fields
    filtered_data = [
        {field: record[field] for field in fields if field in record}
        for record in data
    ]
    return filtered_data


# --------------------------------------
# SQL queries
# --------------------------------------


create_bicycle_table = """
                CREATE TABLE IF NOT EXISTS Bicycle_Info (
                    Bicycle_ID                 INTEGER  PRIMARY KEY,
                    Brand              TEXT     NOT NULL,
                    Type               TEXT     NOT NULL,
                    Frame_Size         TEXT     NOT NULL,
                    Daily_Rental_Rate  TEXT     NOT NULL,
                    Weekly_Rental_Rate TEXT,
                    Purchase_Date      TEXT     NOT NULL,
                    Condition          TEXT     NOT NULL
                        CHECK (Condition IN ('New', 'Good',
                                             'Damaged','Satisfactory')),
                    Status             TEXT     NOT NULL
                        CHECK (Status IN ('Available', 'Rented', 
                                          'Under Maintenance'))
                )
            """

create_rental_table = """
                CREATE TABLE IF NOT EXISTS Rental_History (
                    Transaction_ID  INTEGER  PRIMARY KEY AUTOINCREMENT,
                    Bicycle_ID      INTEGER  NOT NULL,
                    Rental_Date     TEXT     NOT NULL,
                    Due_Date        TEXT, 
                    Date_Returned   TEXT,
                    Member_ID       INTEGER  NOT NULL,
                    FOREIGN KEY (Bicycle_ID) REFERENCES Bicycle_Info(Bicycle_ID)
                    UNIQUE (Bicycle_ID, Member_ID, Rental_Date)
                ) 
            """

create_damage_table = """
                CREATE TABLE IF NOT EXISTS Damage_History (
                    Damage_ID       INTEGER  PRIMARY KEY AUTOINCREMENT,
                    Transaction_ID  INTEGER  NOT NULL,
                    Damage_Charge   REAL     DEFAULT 0,
                    Damage_Details  TEXT     DEFAULT NULL,
                    FOREIGN KEY (Transaction_ID) REFERENCES Rental_History(
                    Transaction_ID)
                ) 
            """


populate_bicycle_table = """
                INSERT OR IGNORE INTO Bicycle_Info (
                    Bicycle_ID, Brand, Type, Frame_Size, Daily_Rental_Rate, 
                    Weekly_Rental_Rate, Purchase_Date, Condition, Status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)   
                """

populate_rental_table = """
                INSERT OR IGNORE INTO Rental_History (
                    Bicycle_ID, Rental_Date, Date_Returned, Member_ID
                ) VALUES (?, ?, ?, ?)
                """

# --------------------------------------
# Main Program
# --------------------------------------

if __name__ == "__main__":

    # Test cases or demonstration for the functions in the database module

    # Demonstrating read_from_csv function
    print("\nTesting 'read_from_csv' function...\n")
    bicycle_data, bicycle_headers = read_from_csv("Bicycle_Info.txt")
    rental_data, rental_headers = read_from_csv("Rental_History.txt")
    print(f"Bicycle headers: {bicycle_headers}\n")
    print(f"Rental headers: {rental_headers}\n")
    time.sleep(1)

    # Demonstrating create_database function,
    # Assuming read_data_from_csv not blank
    print("Testing 'create_database' function...\n")
    create_database()
    time.sleep(1)

    # Demonstrating process_bicycle_data function
    print("\nTesting 'process_bicycle_data' function...")
    normalised_bicycle_data, normalised_headers = process_bicycle_data(
        bicycle_data, bicycle_headers
    )

    #  Demonstrating process_rental_data function
    print("\nTesting 'process_rental_data' function...\n")
    normalised_rental_data = process_rental_data(rental_data)
    time.sleep(1)

    # Demonstrating write_to_table function - populating empty database
    # assuming database was created successfully.
    print("\nTesting 'write_to_table' function...\n")
    write_to_table(normalised_bicycle_data, populate_bicycle_table)
    write_to_table(normalised_rental_data, populate_rental_table)
    time.sleep(1)

    # Demonstrating read_from_database function
    print("\nTesting 'read_from_database' function...\n")
    cannondale_bike_data = read_from_database("Bicycle_Info", "Brand", "Scott")
    print(f"{cannondale_bike_data}\n")
    nike_bike_data = read_from_database("Bicycle_Info", "Brand", "Nike")
    time.sleep(1)

    # Demonstrating filter_row_fields function
    # Assuming read_from_database not blank
    print("\nTesting 'filter_row_fields' function...\n")
    filtered_cannondale_bike_data = filter_row_fields(
        cannondale_bike_data, ("Brand", "Type", "Frame_Size", "Status")
    )
    print(f"{filtered_cannondale_bike_data}\n")
    time.sleep(1)

    # Demonstrating update_database_cell function
    # Changing brand from 'Trek' to 'Scott'
    print("\nTesting 'update_database_cell' function...\n")
    bike_data_before = read_from_database("Bicycle_Info", "Bicycle_ID", "1")

    update_database_cell("Bicycle_Info", {"Bicycle_ID": "1"}, "Brand", "Scott")

    bike_data_after = read_from_database("Bicycle_Info", "Bicycle_ID", "1")
    print("Cell updated successfully.")
    time.sleep(1)
    print(f"Bike data before update: \n\n {bike_data_before}")
    print(f"Bike data after update: \n\n {bike_data_after}")
    time.sleep(1)

    # Demonstrating insert_database_row( function
    print("\nTesting 'insert_database_row' function...\n")
    rental_data = {
        "Bicycle_ID": 3,
        "Rental_Date": "07/11/2024",
        "Due_Date": "13/11/2024",
        "Date_Returned": None,
        "Member_ID": 1001,
    }
    if insert_database_row("Rental_History", rental_data):
        print("Rental transaction recorded successfully.")
    else:
        print(
            "Failed to record rental transaction. "
            "This is likely because this test function has been run twice, "
            "which fails the unique constraint of the database."
        )
