"""
bikeSelect Module

This module provides functionality for recommending bicycles for purchase 
based on rental frequency, age, condition, and type popularity. It also 
calculates the scores for bicycles and suggests how many units should be 
purchased based on a given budget.

Class:
    BikeSelectSystem: Manages bicycle purchase recommendations by calculating 
    and combining various scores such as rental frequency, age, condition, 
    and type popularity, and recommends purchases based on available budget.

Attributes:
    None (Attributes are defined within the class.)

Methods:
    calculate_purchase_cost(): Calculates the purchase cost for each bicycle.
    rental_freq_score(): Computes rental frequency scores for all bicycles.
    age_score(): Computes scores based on the age of each bicycle.
    condition_score(): Computes scores based on the condition of each bicycle.
    type_score(): Computes popularity scores based on bicycle types.
    combined_scores(): Combines all individual scores and ranks bicycles.
    plot_combined_scores(): Displays a scatter plot with color-coded scores.
    recommend_purchase_order(budget, num_types): Recommends the purchase order 
    based on available budget and the number of bicycle types to buy.
    display_purchase_order(purchase_order): Displays the purchase order in both 
    console and HTML formats.
"""

# Date Created: 30/10/24
# Date Last Updated: 10/11/24
# Version: 0.1
# Creator: F434178

# --------------------------------------
# Imports
# --------------------------------------

from database import read_from_database
from datetime import datetime
import time
import matplotlib.pyplot as plt
from IPython.display import display, HTML

# --------------------------
# Function Definitions
# --------------------------


class BicycleSelectSystem:
    """
    Manages bicycle purchase recommendations based on rental frequency, 
    age, condition, and type popularity. Calculates scores for each bicycle 
    and recommends purchases based on a given budget.

    Methods:
    calculate_purchase_cost(): Calculates purchase costs.
    rental_freq_score(): Rental frequency scores for each bicycle.
    age_score(): Bicycle age scores.
    condition_score(): Condition-based scores.
    type_score(): Popularity scores based on type.
    combined_scores(): Final combined scores for each bicycle.
    plot_combined_scores(): Color-coded scatter plot of scores.
    recommend_purchase_order(budget, num_types): Recommends purchase order 
    based on budget.
    display_purchase_order(purchase_order): Displays purchase order in 
    console and HTML.
    """
    def __init__(self):
        self.rental_history = read_from_database("Rental_History")
        self.bicycle_info = read_from_database("Bicycle_Info")

    def calculate_purchase_cost(self, multiplier=5):
        """
        Calculates the purchase cost for each bicycle based on the rental rate.

        Parameters:
        multiplier (int or float): The multiplier to estimate the purchase 
        cost from the rental rate.

        Returns:
        purchase_costs (dict): A dictionary with Bicycle_ID as keys and their
        estimated purchase costs as values.
        """

        purchase_costs = {}
        for bike in self.bicycle_info:
            bike_id = bike["Bicycle_ID"]
            rental_rate = int(bike["Daily_Rental_Rate"].split("/")[0])
            purchase_cost = round(rental_rate * multiplier, 2)
            purchase_costs[bike_id] = purchase_cost

        return purchase_costs

    def rental_freq_score(self):
        """
        Calculates a rental frequency score for each bicycle.

        Parameters:
        None

        Returns:
        rental_scores (dict): A dictionary with Bicycle_ID as keys and their
        rental frequency scores as values. Higher scores go to more frequently
        rented bikes.
        """

        # Count the rentals for each bike
        rental_counts = {}
        for record in self.rental_history:
            bike_id = record["Bicycle_ID"]
            rental_counts[bike_id] = rental_counts.get(bike_id, 0) + 1

        # Calculate the scores
        max_rentals = max(rental_counts.values())
        rental_scores = {
            bike_id: count / max_rentals
            for bike_id, count in rental_counts.items()
        }

        sorted_rental_scores = dict(
            sorted(
                rental_scores.items(), key=lambda item: item[1], reverse=True
            )
        )
        return sorted_rental_scores

    def age_score(self):
        """
        Calculates the age score for each bicycle based on its purchase date.

        Parameters:
        None

        Returns:
        age_scores (dict): A dictionary with Bicycle_ID as keys and their
        age scores as values. Newer bicycles get higher scores.
        """

        # Calculate the age of each bike
        current_date = datetime.now()
        ages = {}
        for record in self.bicycle_info:
            bike_id = record["Bicycle_ID"]
            purchase_date = datetime.strptime(
                record["Purchase_Date"], "%d/%m/%Y"
            )
            days_old = (current_date - purchase_date).days
            ages[bike_id] = days_old

        # Calculate the scores (higher score for younger bikes)
        max_age = max(ages.values())
        age_scores = {
            bike_id: round(1 - (age / max_age), 1)
            for bike_id, age in ages.items()
        }

        # Sort the scores from high to low
        sorted_age_scores = dict(
            sorted(age_scores.items(), key=lambda item: item[1], reverse=True)
        )
        return sorted_age_scores

    def condition_score(self):
        """
        Calculates the condition score for each bicycle based on its condition.

        Parameters:
        None

        Returns:
        condition_scores (dict): A dictionary with Bicycle_ID as keys and their
        condition scores as values. Better conditions have better scores.
        """

        # Define the condition score mapping
        condition_mapping = {
            "New": 1.0,
            "Good": 0.8,
            "Satisfactory": 0.5,
            "Damaged": 0.2,
        }

        # Calculate the condition scores
        condition_scores = {}
        for record in self.bicycle_info:
            bike_id = record["Bicycle_ID"]
            condition = record["Condition"]
            # Assign the score based on condition
            condition_scores[bike_id] = condition_mapping.get(condition, 0.0)

        # Sort the scores from high to low
        sorted_condition_scores = dict(
            sorted(
                condition_scores.items(), key=lambda item: item[1],\
                      reverse=True
            )
        )
        return sorted_condition_scores

    def type_score(self):
        """
        Calculates the popularity score for each bicycle type based on
        rental frequency.

        Parameters:
        None

        Returns:
        type_scores (dict): A dictionary with bicycle type as keys and their
        popularity scores as values, sorted from most popular to least popular.
        """

        # Count the number of rentals for each bike type
        type_counts = {}
        for record in self.rental_history:
            bike_id = record["Bicycle_ID"]
            # Read bicycle info to get type
            bicycle_info = self.bicycle_info
            for bike in bicycle_info:
                if bike["Bicycle_ID"] == bike_id:
                    bike_type = bike["Type"]
                    type_counts[bike_type] = type_counts.get(bike_type, 0) + 1
                    break

        # Calculate the popularity score for each type
        max_rentals = max(
            type_counts.values(), default=1
        )  # Avoid division by zero
        type_scores = {
            bike_type: round(count / max_rentals, 1)
            for bike_type, count in type_counts.items()
        }

        # Sort by score (most popular first)
        sorted_type_scores = dict(
            sorted(type_scores.items(), key=lambda item: item[1], reverse=True)
        )

        return sorted_type_scores

    def combined_scores(
        self,
        rental_weight=0.4,
        age_weight=0.2,
        condition_weight=0.3,
        type_weight=0.1,
    ):
        """
        Combines the individual scores into one dictionary with 
        customizable weightings.

        Parameters:
        rental_weight (float): Weight for rental frequency score.
        age_weight (float): Weight for bicycle age score.
        condition_weight (float): Weight for bicycle condition score.
        type_weight (float): Weight for bicycle type popularity score.

        Returns:
        combined_scores (dict): A dictionary with bicycle ID as keys and their
        combined scores as values.
        """
        rental_scores = self.rental_freq_score()
        age_scores = self.age_score()
        condition_scores = self.condition_score()
        type_scores = self.type_score()

        combined_scores = {}

        for bike_id in rental_scores:
            age_score = age_scores.get(bike_id, 0)
            condition_score = condition_scores.get(bike_id, 0)
            type_score = type_scores.get(bike_id, 0)

            # Apply weights to indiv scores and calculate final combined score
            combined_score = round(
                (
                    rental_scores[bike_id] * rental_weight
                    + age_score * age_weight
                    + condition_score * condition_weight
                    + type_score * type_weight
                ),
                1,
            )
            combined_scores[bike_id] = combined_score

        # Optionally sort the scores in descending order
        sorted_combined_scores = dict(
            sorted(
                combined_scores.items(), key=lambda item: item[1], reverse=True
            )
        )

        return sorted_combined_scores
    
    def plot_combined_scores(self, combined_scores):
        """
        Plots a color-coded scatter plot for combined bicycle scores.
        Higher scores will be in green and lower scores in red.

        Parameters:
        combined_scores (dict): A dictionary where keys are Bicycle_IDs 
        and values are the corresponding combined scores.
        """
        combined_scores = self.combined_scores()

        # Sort combined scores in descending order
        sorted_scores = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)

        # Extract Bicycle IDs and scores
        bike_ids = [str(item[0]) for item in sorted_scores]
        scores = [item[1] for item in sorted_scores]

        # Normalize scores to color-code, create colour map from red to green
        norm = plt.Normalize(min(scores), max(scores))
        cmap = plt.get_cmap("RdYlGn")

        # Plot scatter chart
        plt.figure(figsize=(10, 6))
        scatter = plt
        plt.colorbar(scatter, label='Score')

        # Add labels and title
        plt.xlabel('Bicycle ID')
        plt.ylabel('Combined Score')
        plt.title('Bicycle Combined Scores (Color-Coded Scatter Plot)')

        plt.xticks(rotation=45)  # Rotate x-axis labels for better visibility
        plt.show()

    def recommend_purchase_order(self, budget, num_types):
        """
        Recommends purchase order based on available budget and bicycle scores.

        Parameters:
        budget (float): The available budget for purchasing bicycles.
        num_types (int): The number of different bike types wanted for purchase.

        Returns:
        purchase_order (list): A list of dictionaries containing bicycle IDs 
        and the recommended number of units to purchase.
        """
        purchase_costs = self.calculate_purchase_cost()
        combined_scores = list(self.combined_scores().items())
        selected_bikes = combined_scores[:num_types]

        purchase_order = []
        budget_per_bike = budget / num_types

        for bike_id, _ in selected_bikes:
            cost_per_bike = purchase_costs.get(bike_id, 0)

            if budget_per_bike >= cost_per_bike:

                # Calculate how many units can be bought with remaining budget
                max_units = int(budget_per_bike // cost_per_bike)

                if max_units > 0:
                    purchase_order.append(
                        {
                            "Bicycle_ID": bike_id,
                            "Units_to_Purchase": max_units,
                            "Total_Cost": round(max_units * cost_per_bike, 2),
                        }
                    )

                # Deduct total cost from the remaining budget
                budget -= max_units * cost_per_bike

            if budget <= 0:
                break
        return purchase_order
    
    def display_purchase_order(self, purchase_order):
        """
        Displays the purchase order in a readable format for console
        and HTML for Jupyter notebook.

        Parameters:
        purchase_order (list): A list of dictionaries containing the
        purchase order details.

        Returns:
        None
        """
        if purchase_order:
            if __name__ == "__main__":
                for order in purchase_order:
                    print(f"Bicycle ID: {order['Bicycle_ID']}, "
                      f"Units to Purchase: {order['Units_to_Purchase']}, "
                      f"Total Cost: £{order['Total_Cost']}\n")
            else:

                print("Purchase order is displayed below:")
                # Prepare the HTML table for displaying the results
                table_html = (
                    "<table style='border: 1px solid black; border-collapse: collapse;'>"
                )

                # Table header
                table_html += "<tr>"
                headers = purchase_order[0].keys()
                for header in headers:
                    table_html += (
                        f"<th style='padding: 8px; border: 1px solid black;'>{header}</th>"
                    )
                table_html += "</tr>"

                # Table rows for the purchase order data
                for order in purchase_order:
                    table_html += "<tr>"
                    for value in order.values():
                        table_html += (
                            f"<td style='padding: 8px; border: 1px solid black;'>{value}</td>"
                        )
                    table_html += "</tr>"
                table_html += "</table>"

                # Display the table in the notebook
                display(HTML(table_html))
                
            



# --------------------------------------
# Main Program
# --------------------------------------

if __name__ == "__main__":

    # Test cases or demonstration for the functions in the database module

    bike_select_system = BicycleSelectSystem()

    # Demonstrating calculate_purchase_cost function
    print("\nTesting 'calculate_purchase_cost' function...\n")
    purchase_costs = bike_select_system.calculate_purchase_cost()
    print(f"Rental scores for each bike ID are: \n\n {purchase_costs}")
    time.sleep(1)
    
    # Demonstrating rental_freq_score function
    print("\nTesting 'rental_freq_score' function...\n")
    rental_scores = bike_select_system.rental_freq_score()
    print(f"Rental scores for each bike ID are: \n\n {rental_scores}")
    time.sleep(1)

    # Demonstrating age_score function
    print("\nTesting 'age_score' function...\n")
    age_scores = bike_select_system.age_score()
    print(f"Bicycle Age Scores are: \n\n {age_scores}")
    time.sleep(1)

    # Demonstrating condition_score function
    print("\nTesting 'condition_score' function...\n")
    condition_scores = bike_select_system.condition_score()
    print(f"Bicycle condition scores are: \n\n {condition_scores}")
    time.sleep(1)

    # Demonstrating type_score function
    print("\nTesting 'type_score' function...\n")
    type_scores = bike_select_system.type_score()
    print(f"Bicycle condition scores are: \n\n {type_scores}")
    time.sleep(1)

    # Demonstrating combined_scores function
    print("\nTesting 'combined_scores' function...\n")
    combined_scores = bike_select_system.combined_scores()
    print(f"Bicycle condition scores are: \n")
    for bike_id, score in combined_scores.items():
        print(f"Bicycle ID: {bike_id}, Combined Score: {score}")
    time.sleep(1)

    # Demonstrating recommend_purchase_order function
    print("\nTesting 'recommend_purchase_order' function...\n")
    purchase_order = bike_select_system.recommend_purchase_order(5000, 5)
    print("\nRecommended Bicycle Purchase Order:")
    for order in purchase_order:
        print(f"Bicycle ID: {order['Bicycle_ID']}, "
            f"Units to Purchase: {order['Units_to_Purchase']}, "
            f"Total Cost: £{order['Total_Cost']}\n")


