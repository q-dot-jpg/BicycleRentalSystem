"""
bikeRent Module

This module includes functionality for processing bicycle rentals. 
It makes sure to clean data before completing processes.

Class:

    BicycleRentalSystem: Manages bicycle rentals, member rental limits, and 
    bike availability.

Attributes:
    directory_path (str): The directory path where membership data and other 
    related files are stored.

Methods:
        check_rental_limit(member_id): Checks if a member has reached their 
        rental limit.
        can_member_rent(member_id): Validates if member can rent more bicycles.
        is_bike_rentable(bike_id): Checks if a bicycle is available and not 
        damaged.
        rent_out_bike(rental_data): Processes the rental and updates database.
        display_rent_results(filtered_bike_data): Displays rental details.
        get_due_date(days_to_add=7): Returns the return date in "DD/MM/YYYY" 
        format.
"""

# Date Created: 30/10/24
# Date Last Updated: 10/11/24
# Version: 0.1
# Creator: F434178

# --------------------------------------
# Imports
# --------------------------------------

import membershipManager as membership_manager  
from database import (
    read_from_database,
    filter_row_fields,
    update_database_cell,
    insert_database_row,
    date_isvalid,
)
from datetime import datetime, timedelta
import time
from IPython.display import display, HTML
import sqlite3

# --------------------------
# Function Definitions
# --------------------------


class BicycleRentalSystem:
    """
    A class to manage the rental of bicycles in a bike rental system.

    Attributes:
        directory_path (str): The directory path where membership data and
        other related files are stored.

    Methods:
        check_rental_limit(member_id): Checks if a member has reached their
        rental limit.
        can_member_rent(member_id): Validates if member can rent more bicycles.
        is_bike_rentable(bike_id): Checks if a bicycle is available and not
        damaged.
        rent_out_bike(rental_data): Processes the rental and updates database.
        display_rent_results(filtered_bike_data): Displays rental details.
        get_due_date(days_to_add=7): Returns the return date in "DD/MM/YYYY"
        format.
    """

    def __init__(self):
        self.directory_path = "./data/"

    def check_rental_limit(self, member_id):
        """
        Checks if a member has reached their rental limit.

        Parameters:
        member_id (int): The ID of the member.

        Returns:
        bool: True if the member can rent more bicycles, False otherwise.
        """
        memberships = membership_manager.load_memberships(
            self.directory_path + "members.txt"
        )
        limit = membership_manager.get_rental_limit(member_id, memberships)
        total_rented = read_from_database(
            "Rental_History", "Member_ID", member_id
        )

        # designates rentals as active if return date is null
        active_rentals = [
            transaction
            for transaction in total_rented
            if transaction["Date_Returned"] is None
        ]

        # Check if the member has reached their rental limit
        if len(active_rentals) < limit:
            return True
        else:
            print(f"Active rental limit ({limit}) reached.")
            return False

    def can_member_rent(self, member_id):
        """
        Checks if a member is eligible to rent bicycles.

        Parameters:
        member_id (int): The ID of the member.

        Returns:
        bool: True if the member can rent bicycles, False otherwise.
        """
        memberships = membership_manager.load_memberships(
            self.directory_path + "members.txt"
        )

        if not membership_manager.check_membership(member_id, memberships):
            print(
                f"Membership is not valid for member {member_id}. "
                "Rental not completed"
            )
            return False

        if not self.check_rental_limit(member_id):
            print(
                f"This member {member_id} cannot rent any more bikes. "
                "Rental not completed."
            )
            return False

        return True

    def is_bike_rentable(self, bike_id):
        """
        Checks if a bicycle is available for rent and not damaged.

        Parameters:
        bike_id (int): The ID of the bicycle.

        Returns:
        bool: True if the bicycle is available and in good condition, False
        otherwise.
        """
        # Pull row of data for wanted bicycle out of database
        wanted_bike = read_from_database("Bicycle_Info", "Bicycle_ID", bike_id)

        if wanted_bike:
            if (
                wanted_bike[0]["Status"] == "Available"
                and wanted_bike[0]["Condition"] != "Damaged"
            ):
                return True
            else:
                print(
                    "This bicycle is not available or is damaged. "
                    "Rental not completed"
                )
                return False
        else:
            print("Bicycle not found. Rental not completed")
            return False

    def get_due_date(self, days_to_add=7):
        """
        Returns the due date by adding a specified number of days to the
        current date.

        Parameters:
        days_to_add (int): The number of days to add to the current date.
        Default is 7.

        Returns:
        str: The due date as a string.
        """
        current_date = datetime.now()
        due_date = current_date + timedelta(days=days_to_add)
        return due_date.strftime("%d/%m/%Y")

    def rent_out_bike(self, rental_data):
        """
        Cleans the incoming rental data, and processes the bike rental
        transaction.

        Parameters:
        rental_data (dict): A dictionary containing the rental details,
        including Member ID, Bicycle ID and Due Date.

        Returns:
        None
        """
        member_id = rental_data["Member_ID"]
        bike_id = rental_data["Bicycle_ID"]
        due_date = rental_data["Due_Date"]
        rental_date = rental_data["Rental_Date"]

        # cleans dates
        valid_due_date = date_isvalid(due_date)
        valid_rental_date = date_isvalid(rental_date)

        if (valid_rental_date == False) or (valid_due_date == False):
            print(
                f"due date '{due_date}' or rental date '{rental_date}' "
                "not valid. Please try again in dd/mm/yyyy format."
            )
            return None

        # makes sure due date is after rental date
        check_due_date = datetime.strptime(due_date, "%d/%m/%Y")
        check_rental_date = datetime.strptime(rental_date, "%d/%m/%Y")

        if check_rental_date >= check_due_date:
            print(
                f"Rental date '{rental_date}' is not before due date"
                f" '{due_date}'. Please try again."
            )
            return None

        try:
            # Check if the bike already rented by same member on same date
            existing_rentals = read_from_database(
                "Rental_History", "Bicycle_ID", bike_id
            )

            for record in existing_rentals:
                if (
                    str(record["Member_ID"]) == member_id
                    and str(record["Rental_Date"]) == rental_date
                ):
                    print(
                        f"Error: A rental record for this bike already exists "
                        f"for member {member_id} and bike {bike_id} on "
                        f"{rental_date}. Rental cannot be processed."
                    )
                    # Update status to available
                    update_database_cell(
                        "Bicycle_Info",
                        {"Bicycle_ID": bike_id},
                        "Status",
                        "Available",
                    )
                    return None

            if self.can_member_rent(member_id) and self.is_bike_rentable(
                bike_id
            ):
                # Update status to 'Rented', update rental history transaction
                update_database_cell(
                    "Bicycle_Info", {"Bicycle_ID": bike_id}, "Status", "Rented"
                )
                insert_database_row("Rental_History", rental_data)
                print("Bicycle has been rented. Displaying key details:")
                time.sleep(1)

                # Get bike data to display
                bike = read_from_database("Bicycle_Info", "Bicycle_ID", bike_id)
                filtered_bike_data = filter_row_fields(
                    bike,
                    (
                        "Bicycle_ID",
                        "Brand",
                        "Type",
                        "Daily_Rental_Rate",
                        "Weekly_Rental_Rate",
                    ),
                )

                filtered_bike_data[0]["Due_Date"] = due_date

                # Display bike data
                self.display_rent_results(filtered_bike_data)
            else:
                return None
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return None

    def display_rent_results(self, filtered_bike_data):
        """
        Displays the rental results in a readable format.

        Parameters:
        filtered_bike_data (list): A list of dictionaries containing bike
        rental details.

        Returns:
        None
        """
        if filtered_bike_data:
            if __name__ == "__main__":
                print(filtered_bike_data)

            else:
                # Prepare the HTML table for displaying the results
                table_html = (
                    "<table style='border: 1px solid black;"
                    "border-collapse: collapse;'>"
                )

                # Table header
                table_html += "<tr>"
                for header in filtered_bike_data[0].keys():
                    table_html += (
                        f"<th style='padding: 8px;"
                        f"border: 1px solid black;'>{header}</th>"
                    )
                table_html += "</tr>"

                # Table row for the bike data
                for bike in filtered_bike_data:
                    table_html += "<tr>"
                    for value in bike.values():  # Iterate over each bike val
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

    # Test cases or demonstration for the functions in the bikeRent module

    bicycle_rental_system = BicycleRentalSystem()

    member_id = "1001"
    bike_id = "37"

    # Demonstrating check_rental_limit function
    print("\nTesting 'check_rental_limit' function...\n")
    rent_more = bicycle_rental_system.check_rental_limit(member_id)
    print(f"Does member '{member_id}' have more limit room? {rent_more}\n")
    time.sleep(1)

    # Demonstrating can_member_rent function
    print("\nTesting 'can_member_rent' function...\n")
    rent_bike = bicycle_rental_system.can_member_rent(member_id)
    print(f"Can member '{member_id}' rent bicycles? {rent_bike}\n")

    time.sleep(1)

    # Demonstrating is_bike_rentable function
    print("\nTesting 'is_bike_rentable' function...\n")
    rent_answer = bicycle_rental_system.is_bike_rentable(bike_id)
    print(f"Is bike '{bike_id}' rentable? {rent_answer}")
    time.sleep(1)

    # Demonstrating get_due_date function
    print("\nTesting 'get_due_date' function...\n")
    due_date = bicycle_rental_system.get_due_date(10)
    print(f"Due date has been set in 10 days: to {due_date} ")
    time.sleep(1)

    # Demonstrating rent_out_bike function
    print("\nTesting 'rent_out_bike' function...\n")
    rental_data = {
        "Bicycle_ID": "47",
        "Rental_Date": "08/09/2024",
        "Due_Date": "10/11/2024",
        "Date_Returned": None,
        "Member_ID": "4440",
    }
    bicycle_rental_system.rent_out_bike(rental_data)
    time.sleep(1)
