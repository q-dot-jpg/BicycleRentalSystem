"""
bikeReturn Module

This module includes functionality for handling  the return of bicycles. 
It makes sure to clean data before completing processes.

Class:
    BicycleReturnSystem: Handles the return process of rented bicycles, 
    including late fees, damage charges, and updating rental status.

Attributes:
    directory_path (str): The directory path where membership data and other 
    related files are stored.

Methods:
        is_rental_active(bike_id): Checks if an active rental record exists
        get_daily_rate(bike_id): Retrieves the daily rental rate for a bicycle.
        calculate_late_fee(date_returned, daily_rate, bike_id): Calculates 
        late fees based on the return date and daily rental rate.
        add_damage_details()(self, return_data, late_fee, rowid, bike_id):
        adds details and damage charge to damage table, updates bike table
        return_bike(return_data): Processes the return of a bicycle, including 
        updating the status, recording return date, and applying charges.
"""

# Date Created: 30/10/24
# Date Last Updated: 10/11/24
# Version: 0.1
# Creator: F434178

# --------------------------------------
# Imports
# --------------------------------------

from database import (
    read_from_database,
    filter_row_fields,
    update_database_cell,
    insert_database_row,
    date_isvalid,
)
from datetime import datetime, timedelta
import time
import sqlite3

# --------------------------
# Function Definitions
# --------------------------

class BicycleReturnSystem:
    """
    A system to manage the return process of rented bicycles, including
    validation, late fee calculation, condition updates, and recording
    damage charges.

    Methods:
    - __init__(): Initializes the BicycleReturnSystem instance.
    - is_rental_active(bike_id): Checks if a bicycle is being rented.
    - get_daily_rate(bike_id): Retrieves the daily rental rate for a bicycle.
    - calculate_late_fee(date_returned, daily_rate, bike_id): Calculates late
      fees based on the return date and daily rate.
    - add_damage_details()(self, return_data, late_fee, rowid, bike_id):
      adds details and damage charge to damage table, updates bike table
    - return_bike(rental_data): Processes the return of a bicycle, including
      updating the status, recording return date, and applying any additional
      charges.
    """

    def __init__(self):
        self.directory_path = "./data/"

    def is_rental_active(self, bike_id):
        """
        Checks if the bicycle with the given ID is currently rented.

        Parameters:
        bike_id (str): The ID of the bicycle to check.

        Returns:
        bool: True if the bicycle has an active rental, False otherwise.
        """

        rental_data = read_from_database("Rental_History", "Bicycle_ID", bike_id)
        rental_isactive = [
            record for record in rental_data if record["Date_Returned"] is None
        ]

        if rental_isactive:
            return True
        else:
            print("No active rental record found for this bike.")
            return False

    def get_daily_rate(self, bike_id):
        """
        Fetches the daily rental rate for a given bike from the Bicycle_Info
        table. The rate is returned as a numerical value, without the '/day'
        suffix.

        Parameters:
        bike_id (str): The unique identifier for the bicycle whose rental
        rate is being fetched.

        Returns:
        float: The daily rental rate for the specified bicycle.
        """
        bike_info = read_from_database("Bicycle_Info", "Bicycle_ID", bike_id)
        filtered_info = filter_row_fields(bike_info, ["Daily_Rental_Rate"])

        daily_rate = filtered_info[0]["Daily_Rental_Rate"]

        # Convert the daily_rate to a numerical value (remove '/day')
        daily_rate = float(daily_rate.split("/")[0])
        return daily_rate

    def calculate_late_fee(self, due_date, date_returned, daily_rate):
        """
        Calculates the late fee for a returned bike based on the daily rental
        rate and an additional £5 for each overdue day.

        Parameters:
        date_returned (str): The return date in "DD/MM/YYYY" format.
        daily_rate (float): The daily rental rate for the bicycle.
        bike_id (str): The unique ID of the bicycle.

        Returns:
        float: The late fee if the bike is returned late, else 0.00.
        """
        if not due_date:
            print("Ideal return date unknown. No late fees applied")
            late_fee = 0.00
            return late_fee

        ideal_due_date = datetime.strptime(due_date, "%d/%m/%Y")
        date_returned = datetime.strptime(date_returned, "%d/%m/%Y")
        days_late = (date_returned - ideal_due_date).days

        if days_late > 0:
            late_fee = days_late * (daily_rate + 5)
            print(f"Bike is {days_late} days late. Late fee is £{late_fee}.")
            return late_fee
        else:
            late_fee = 0.00
            return late_fee

    def add_damage_details(self, return_data, late_fee, rowid, bike_id):
        """
        Adds damage details and charges to the Damage_History table and updates
        the bicycle's condition if damage is reported.

        Parameters:
        return_data (dict): A dictionary containing damage charge and details.
        late_fee (float): The late fee associated with the return.
        rowid (int): The transaction ID for the rental.
        bike_id (int): The ID of the returned bicycle.

        Returns:
        None
        """
        if (
            int(return_data["Damage_Charge"]) > 0
            or return_data["Damage_Details"] != None
        ):
            damage_charge = return_data["Damage_Charge"]
            damage_details = return_data["Damage_Details"]
            print(f"Damage found requiring £{damage_charge} in fees")
            insert_database_row(
                "Damage_History",
                {
                    "Transaction_ID": rowid,
                    "Damage_Charge": damage_charge,
                    "Damage_Details": damage_details,
                },
            )
            print(
                f"Total extra charges amount to: "
                f"£{late_fee + damage_charge}"
            )

            # Update status to 'Rented', update rental history transaction
            update_database_cell(
                "Bicycle_Info", {"Bicycle_ID": bike_id}, "Condition", "Damaged"
            )

    def return_bike(self, return_data):
        """
        Processes the return of a rented bike, including data cleaning,
        calculating late fees, updating bike status, and applying damage
        charges.

        Parameters:
        return_data (dict): dictionary containing rental details like bike ID,
        actual return date, due date in "DD/MM/YYYY" format, damage details,
        damage charge

        Returns:
        None: is the bicycle was not returned successfully
        """
        bike_id = return_data["Bicycle_ID"]
        date_returned = return_data["Date_Returned"]

        # cleans dates
        valid_date_returned = date_isvalid(date_returned)
        if not valid_date_returned:
            print(
                f"date_returned '{date_returned}' not valid. Please try again"
                " in dd/mm/yyyy format."
            )
            return None

        if self.is_rental_active(bike_id):
            try:

                # Update the Rental_history table with return date and charges
                update_database_cell(
                    "Rental_History",
                    {"Bicycle_ID": bike_id, "Date_Returned": None},
                    "Date_Returned",
                    date_returned,
                )

                # Gets other parameters from rental_history row

                bikes = read_from_database(
                    "Rental_History", "Bicycle_ID", bike_id
                )

                matched_row = next(
                    (
                        bike
                        for bike in bikes
                        if bike["Date_Returned"] == date_returned
                    ),
                    None,
                )

                if matched_row:
                    # If a row with the specific Date_Returned is found
                    # get the rowid and the due date
                    rowid = matched_row["Transaction_ID"]
                    due_date = matched_row["Due_Date"]
                    rental_date = matched_row["Rental_Date"]

                    # makes sure due date is after rental date
                    check_return_date = datetime.strptime(
                        date_returned, "%d/%m/%Y"
                    )
                    check_rental_date = datetime.strptime(
                        rental_date, "%d/%m/%Y"
                    )

                    if check_rental_date >= check_return_date:
                        print(
                            f"Rental date '{rental_date}' is not before date "
                            f"returned '{date_returned}'. Please try again."
                        )
                        # Update the Rental_history return date back to null
                        update_database_cell(
                            "Rental_History",
                            {
                                "Bicycle_ID": bike_id,
                                "Date_Returned": date_returned,
                            },
                            "Date_Returned",
                            None,
                        )
                        return None

                # Updates bike status to "Available" in the Bicycle_Info table
                update_database_cell(
                    "Bicycle_Info",
                    {"Bicycle_ID": bike_id},
                    "Status",
                    "Available",
                )

                daily_rate = self.get_daily_rate(bike_id)
                late_fee = self.calculate_late_fee(
                    due_date, date_returned, daily_rate
                )

                self.add_damage_details(return_data, late_fee, rowid, bike_id)

                print("Bicycle Successfully Returned.")

            except sqlite3.Error as e:
                print(f"Database error: {e}")
                return None
            
# --------------------------
# Main Program
# --------------------------

if __name__ == "__main__":

    # Test cases or demonstration for the functions in the bikeReturn module
    # Test after BikeRent module test cases.

    bicycle_return_system = BicycleReturnSystem()

    bike_id = "16"
    due_date = "15/12/2024"
    date_returned = "01/01/2025"

    # Demonstrating is_rental_active function
    print("\nTesting 'is_rental_active' function...\n")
    rental = bicycle_return_system.is_rental_active(bike_id)
    print(f"Is rental active? answer: {rental}")
    time.sleep(1)

    # Demonstrating get_daily_rate function
    print("\nTesting 'get_daily_rate' function...\n")
    daily_rate = bicycle_return_system.get_daily_rate(bike_id)
    print(f"Daily rate is £{daily_rate} a day")
    time.sleep(1)

    # Demonstrating calculate_late_fee function
    print("\nTesting 'calculate_late_fee' function...\n")
    fee = bicycle_return_system.calculate_late_fee(
        due_date, date_returned, daily_rate
    )
    time.sleep(1)

    # Demonstrating return_bike function
    print("\nTesting 'return_bike' function...\n")

    return_data = {
        "Bicycle_ID": "47",
        "Date_Returned": "20/11/2024",
        "Damage_Charge": 50,
        "Damage_Details": "Handlebars broken",
    }

    bicycle_return_system.return_bike(return_data)