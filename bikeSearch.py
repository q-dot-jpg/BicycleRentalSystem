"""
bikeSearch Module

This module defines the `BicycleSearchSystem` class, which allows a store 
manager to search for bicycles based on various parameters such as brand, 
type, and frame size. The class provides functionality to filter bicycles 
and display their key details, including rental status, rental rate, and 
condition. The search results are presented either in the console or as 
an HTML table, depending on the environment.

Class:

BicycleSearchSystem:
    A class for managing bicycle searches. It provides methods to search 
    bicycles by different parameters (brand, type, frame size) and display 
    the results with relevant details like rental rates, condition, and status.

Functions:

search_bicycles(wanted_column, wanted_data):
    Searches for bicycles based on a specified column (e.g., "Brand", "Type", 
    "Frame_Size") and the corresponding search term (e.g., "Trek", "Mountain 
    Bike", "Medium"). Returns a list of bicycles that match the search 
    criteria, including details like bicycle ID, rental rates, condition, 
    and status.

display_search_results(results):
    Displays the search results. If results are found, it either prints a 
    formatted text-based table in the console or generates an HTML table for 
    viewing in jupyter notebook. The table includes key details such as 
    bicycle ID, brand, type, frame size, rental rates, condition, and status.

"""

# Date Created: 30/10/24
# Date Last Updated: 10/11/24
# Version: 0.1
# Creator: F434178

# --------------------------
# Imports
# --------------------------

from database import read_from_database, filter_row_fields
import time
from IPython.display import display, HTML

# --------------------------
# Class Methods Definitions
# --------------------------


class BicycleSearchSystem:
    """
    A class for searching and displaying bicycles from the store's inventory
    based on parameters like brand, type, and frame size.

    Attributes:
    -----------
    table_name (str): The name of the bicycle database table.
    search_fields (list): List of columns for search (e.g., 'Brand', 'Type').
    result_fields (list): List of fields to display in the results.

    Methods:
    --------
    search_bicycles(wanted_column, wanted_data):
        Searches bicycles based on the specified column and value.

    display_search_results(results):
        Displays the search results in a readable format (console or HTML).
    """

    def __init__(self):
        self.table_name = "Bicycle_Info"
        self.search_fields = ["Brand", "Type", "Frame_Size"]
        self.result_fields = [
            "Bicycle_ID",
            "Brand",
            "Type",
            "Frame_Size",
            "Daily_Rental_Rate",
            "Weekly_Rental_Rate",
            "Condition",
            "Status",
        ]

    def search_bicycles(self, wanted_column, wanted_data):
        """
        Searches for bicycles from a given column and datatype.

        Parameters:
        wanted_column (str): The column to search by ("Brand",
        "Type", "Frame_Size")
        wanted_data (str): The data to search for within the
        column (e.g. "Trek, "Mountain Bike", "Large")

        Returns:
        filtered data: (list): List of matching bicycles or an empty list
        if none found.
        """
        try:
            if wanted_column not in self.search_fields:
                print(
                    f"Invalid datatype to search by: {wanted_column}."
                    "Please use one of {self.search_fields}."
                )
                return []

            data = read_from_database(self.table_name, wanted_column, wanted_data)

            if data:
                filtered_data = filter_row_fields(data, self.result_fields)
                return filtered_data

            else:
                print(
                    f"No results found for {wanted_data} in '{wanted_column}'."
                )
                return []
        except ValueError as e:
            print(f"Input error: {e}")
            return []

    def display_search_results(self, filtered_bike_data):
        """
        Displays the bicycle search results. Displays a simple version if name
        = main for testing purposes, and a HTML version to be pulled into
        jupyter notebook.

        Parameters:
        results (list): The list of dictionaries containing the search results
        """
        if not filtered_bike_data:
            print("No results found.")
            return

        # Check if running in a script or Jupyter notebook
        if __name__ == "__main__":

            # Print results in the console
            for bicycle in results:
                print(
                    f"Bicycle ID: {bicycle['Bicycle_ID']}, "
                    f"Brand: {bicycle['Brand']}, Type: {bicycle['Type']}, "
                    f"Frame Size: {bicycle['Frame_Size']}, "
                    f"Daily_Rental_Rate: {bicycle['Daily_Rental_Rate']}, "
                    f"Weekly_Rental_Rate: {bicycle['Weekly_Rental_Rate']}, "
                    f"Condition: {bicycle['Condition']}, "
                    f"Status: {bicycle['Status']}"
                )
            print(f"\n")

        else:
            # Prepare the HTML table for displaying the results
            table_html = (
                "<table style='border: 1px solid black; "
                "border-collapse: collapse;'>"
            )

            # Table header
            table_html += "<tr>"
            for header in filtered_bike_data[0].keys():
                table_html += (
                    f"<th style='padding: 8px; border: "
                    f"1px solid black;'>{header}</th>"
                )
            table_html += "</tr>"

            # Table rows for the bike data
            for bike in filtered_bike_data:
                table_html += "<tr>"
                for value in filtered_bike_data[0].values():
                    table_html += (
                        f"<td style='padding: 8px; border: "
                        f"1px solid black;'>{value}</td>"
                    )
                table_html += "</tr>"
            table_html += "</table>"

            # Display the table in the notebook
            display(HTML(table_html))


# --------------------------
# Main Program
# --------------------------

if __name__ == "__main__":

    # Test cases or demonstration for the functions in the bikeSearch module

    # Initialize the BicycleSearchSystem instance
    system = BicycleSearchSystem()

    # Demonstrating search_bicycles function
    print("\nTesting 'search_bicycles' function...\n")
    column_name = "Brand"
    data_name = "Trek"
    results = system.search_bicycles(column_name, data_name)
    time.sleep(1)

    # Demonstrating display_search_results function
    # Assuming 'results' is populated
    print("\nTesting 'display_search_results' function...\n")
    time.sleep(1)
    system.display_search_results(results)
