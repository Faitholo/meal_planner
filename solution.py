import argparse
import sys
import random


meal_data = {
    "Breakfast": {
        "General": [
            "Scrambled eggs with spinach",
            "Greek yogurt with nuts",
            "Smoothie bowl",
            "Oatmeal with fruits",
            "Pancakes with maple syrup",
            "Breakfast burrito with eggs and cheese"
        ],
        "Vegetarian": [
            "Avocado toast with seeds",
            "Cottage cheese with berries",
            "Vegetable omelette",
            "Banana pancakes",
            "Muesli with milk and apples"
        ],
        "Vegan": [
            "Tofu scramble with veggies",
            "Peanut butter oatmeal",
            "Vegan banana muffins",
            "Almond milk smoothie",
            "Chia seed pudding with coconut milk"
        ],
        "Gluten-free": [
            "Chia seed pudding",
            "Rice cakes with almond butter",
            "Fruit salad with honey",
            "Egg muffins",
            "Gluten-free granola with yogurt"
        ]
    },
    "Lunch": {
        "General": [
            "Tuna sandwich",
            "Chicken wrap",
            "Spaghetti bolognese",
            "Rice and beans",
            "Grilled cheese with tomato soup",
            "BBQ chicken with coleslaw"
        ],
        "Vegetarian": [
            "Caprese sandwich",
            "Veggie wrap with hummus",
            "Spinach and ricotta lasagna",
            "Stuffed sweet potatoes",
            "Vegetable fried rice"
        ],
        "Vegan": [
            "Falafel wrap",
            "Grilled veggie sandwich",
            "Chickpea salad",
            "Lentil soup with flatbread",
            "Vegan burrito bowl"
        ],
        "Keto": [
            "Zucchini noodles with meat sauce",
            "Cauliflower rice stir-fry",
            "Eggplant lasagna",
            "Chicken Caesar salad (no croutons)",
            "Baked salmon with asparagus"
        ]
    },
    "Dinner": {
        "General": [
            "Grilled chicken with veggies",
            "Salmon with quinoa",
            "Tomato soup with bread",
            "Vegetable stir-fry",
            "Beef stew with potatoes",
            "Shrimp pasta"
        ],
        "Vegetarian": [
            "Vegetable curry with rice",
            "Stuffed bell peppers",
            "Eggplant parmesan",
            "Mushroom risotto",
            "Vegetarian chili with cornbread"
        ],
        "Vegan": [
            "Lentil stew",
            "Chickpea stir-fry",
            "Vegan shepherd's pie",
            "Stuffed zucchini boats",
            "Sweet potato and black bean tacos"
        ],
        "Low-carb": [
            "Zucchini stir-fry",
            "Mushroom soup",
            "Cauliflower pizza",
            "Turkey lettuce wraps",
            "Grilled steak with broccoli"
        ]
    },
    "Snacks": {
        "General": [
            "Apple slices with peanut butter",
            "Carrot sticks with hummus",
            "Chocolate chip cookies",
            "Potato chips",
            "Cheese and crackers",
            "Popcorn"
        ],
        "Vegan": [
            "Trail mix",
            "Fruit salad",
            "Roasted chickpeas",
            "Vegan protein bar",
            "Banana with almond butter"
        ],
        "Healthy": [
            "Granola bar",
            "Greek yogurt",
            "Celery with peanut butter",
            "Baked kale chips",
            "Hard-boiled eggs"
        ],
        "Indulgent": [
            "Cupcakes",
            "Ice cream",
            "Brownies",
            "Donuts",
            "Chocolate truffles"
        ]
    }
}


def normalize_input(value):
    """Normalize input values by capitalizing first letter."""
    return value.strip().capitalize()


def parse_list_input(input_string):
    """Parse comma-separated input into a list of normalized values."""
    if not input_string or not input_string.strip():
        return []
    return [normalize_input(item) for item in input_string.split(',') if item.strip()]


def validate_categories(categories):
    """Validate that all categories exist in meal_data."""
    available_categories = list(meal_data.keys())
    invalid_categories = [cat for cat in categories if cat not in available_categories]
    
    if invalid_categories:
        return False, f"ERROR: Meal category not found. Available categories: {', '.join(available_categories)}."
    return True, None


def validate_diets(diets):
    """Validate that all diets exist in at least one category."""
    available_diets = set()
    for category_meals in meal_data.values():
        available_diets.update(category_meals.keys())
    
    invalid_diets = [diet for diet in diets if diet not in available_diets]
    
    if invalid_diets:
        return False, "ERROR: Diet not found. Available options: General, Vegetarian, Vegan, Keto, Gluten-free, Low-carb, Healthy, Indulgent."
    return True, None


def get_meal_suggestions(categories, diets):
    """Get meal suggestions for given categories and diets."""
    suggestions = []
    
    for category in categories:
        for diet in diets:
            if category in meal_data and diet in meal_data[category]:
                meals = meal_data[category][diet]
                if meals:
                    suggestion = {
                        'category': category,
                        'diet': diet,
                        'meals': meals,
                        'is_error': False
                    }
                    suggestions.append(suggestion)
                else:
                    suggestion = {
                        'category': category,
                        'diet': diet,
                        'error_message': f"ERROR: No meals found for {category} with diet {diet}.",
                        'is_error': True
                    }
                    suggestions.append(suggestion)
            else:
                suggestion = {
                    'category': category,
                    'diet': diet,
                    'error_message': f"ERROR: No meals found for {category} with diet {diet}.",
                    'is_error': True
                }
                suggestions.append(suggestion)
    
    return suggestions


def main():
    """Main function to handle CLI arguments and execute meal planning logic."""
    parser = argparse.ArgumentParser(
        description='Meal Plan Application - Get meal suggestions based on category and diet preferences'
    )
    
    parser.add_argument(
        '--category',
        type=str,
        help='Meal category (can be comma-separated list): Breakfast, Lunch, Dinner, Snacks'
    )
    
    parser.add_argument(
        '--diet',
        type=str,
        help='Diet type (can be comma-separated list): General, Vegetarian, Vegan, Keto, Gluten-free, Low-carb, Healthy, Indulgent'
    )
    
    args = parser.parse_args()
    
    if args.category is None or args.diet is None:
        print("ERROR: Invalid input. Please try again!")
        sys.exit(1)
    
    categories = parse_list_input(args.category)
    diets = parse_list_input(args.diet)
    
    if not categories:
        print("ERROR: Empty input received. Please enter a valid choice.")
        sys.exit(1)
    
    if not diets:
        print("ERROR: Empty input received. Please enter a valid choice.")
        sys.exit(1)
    
    valid_categories, category_error = validate_categories(categories)
    if not valid_categories:
        print(category_error)
        sys.exit(1)
    
    valid_diets, diet_error = validate_diets(diets)
    if not valid_diets:
        print(diet_error)
        sys.exit(1)
    
    suggestions = get_meal_suggestions(categories, diets)
    
    for suggestion in suggestions:
        if suggestion['is_error']:
            print(suggestion['error_message'])
        else:
            print("SUCCESS: here is your meal suggestion:")
            print(f"Category: {suggestion['category']} - Diet: {suggestion['diet']}")
            for i, meal in enumerate(suggestion['meals'], 1):
                print(f"{i}. {meal}")


if __name__ == "__main__":
    main()