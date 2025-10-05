#!/usr/bin/env python3
"""
Comprehensive test suite for the Meal Planner Application.

Tests cover all success cases, error scenarios, edge cases, and combinations
of multiple inputs to ensure the program handles every possible outcome.
"""

import unittest
import sys
import subprocess
import os
from unittest.mock import patch, Mock
import random

# Add the current directory to sys.path to import solution
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from solution import (
    normalize_input, parse_list_input, validate_categories, validate_diets,
    get_meal_suggestions, meal_data
)


class TestMealPlannerUnit(unittest.TestCase):
    """Unit tests for individual functions in the meal planner."""
    
    def test_normalize_input(self):
        """Test input normalization function."""
        self.assertEqual(normalize_input("breakfast"), "Breakfast")
        self.assertEqual(normalize_input("LUNCH"), "Lunch")
        self.assertEqual(normalize_input("dinner"), "Dinner")
        self.assertEqual(normalize_input("  snacks  "), "Snacks")
        self.assertEqual(normalize_input("vegan"), "Vegan")
        self.assertEqual(normalize_input("GENERAL"), "General")
    
    def test_parse_list_input(self):
        """Test parsing of comma-separated input."""
        # Valid inputs
        self.assertEqual(parse_list_input("breakfast,lunch"), ["Breakfast", "Lunch"])
        self.assertEqual(parse_list_input("vegan, vegetarian"), ["Vegan", "Vegetarian"])
        self.assertEqual(parse_list_input("dinner"), ["Dinner"])
        
        # Empty inputs
        self.assertEqual(parse_list_input(""), [])
        self.assertEqual(parse_list_input("   "), [])
        self.assertEqual(parse_list_input(None), [])
        
        # Inputs with extra spaces
        self.assertEqual(parse_list_input(" breakfast , lunch , dinner "), 
                        ["Breakfast", "Lunch", "Dinner"])
        
        # Inputs with empty items
        self.assertEqual(parse_list_input("breakfast,,lunch"), ["Breakfast", "Lunch"])
    
    def test_validate_categories(self):
        """Test category validation."""
        # Valid categories
        valid, error = validate_categories(["Breakfast"])
        self.assertTrue(valid)
        self.assertIsNone(error)
        
        valid, error = validate_categories(["Breakfast", "Lunch", "Dinner"])
        self.assertTrue(valid)
        self.assertIsNone(error)
        
        # Invalid categories
        valid, error = validate_categories(["InvalidCategory"])
        self.assertFalse(valid)
        self.assertIn("ERROR: Meal category not found", error)
        
        valid, error = validate_categories(["Breakfast", "InvalidCategory"])
        self.assertFalse(valid)
        self.assertIn("ERROR: Meal category not found", error)
    
    def test_validate_diets(self):
        """Test diet validation."""
        # Valid diets
        valid, error = validate_diets(["General"])
        self.assertTrue(valid)
        self.assertIsNone(error)
        
        valid, error = validate_diets(["Vegan", "Vegetarian"])
        self.assertTrue(valid)
        self.assertIsNone(error)
        
        # Invalid diets
        valid, error = validate_diets(["InvalidDiet"])
        self.assertFalse(valid)
        self.assertIn("ERROR: Diet not found", error)
        
        valid, error = validate_diets(["General", "InvalidDiet"])
        self.assertFalse(valid)
        self.assertIn("ERROR: Diet not found", error)
    
    def test_get_meal_suggestions_valid(self):
        """Test meal suggestion generation for valid inputs."""        
        # Single category, single diet
        suggestions = get_meal_suggestions(["Breakfast"], ["General"])
        self.assertEqual(len(suggestions), 1)
        self.assertFalse(suggestions[0]['is_error'])
        self.assertEqual(suggestions[0]['category'], "Breakfast")
        self.assertEqual(suggestions[0]['diet'], "General")
        self.assertEqual(suggestions[0]['meals'], meal_data["Breakfast"]["General"])
        
        # Multiple categories, single diet
        suggestions = get_meal_suggestions(["Breakfast", "Lunch"], ["General"])
        self.assertEqual(len(suggestions), 2)
        for i, suggestion in enumerate(suggestions):
            self.assertFalse(suggestion['is_error'])
        
        # Single category, multiple diets
        suggestions = get_meal_suggestions(["Breakfast"], ["General", "Vegan"])
        self.assertEqual(len(suggestions), 2)
        self.assertEqual(suggestions[0]['diet'], "General")
        self.assertEqual(suggestions[1]['diet'], "Vegan")
        
        # Multiple categories, multiple diets
        suggestions = get_meal_suggestions(["Breakfast", "Lunch"], ["General", "Vegan"])
        self.assertEqual(len(suggestions), 4)  # 2 categories × 2 diets
    
    def test_get_meal_suggestions_invalid(self):
        """Test meal suggestion generation for invalid combinations."""
        # Invalid category
        suggestions = get_meal_suggestions(["InvalidCategory"], ["General"])
        self.assertEqual(len(suggestions), 1)
        self.assertTrue(suggestions[0]['is_error'])
        self.assertIn("ERROR: No meals found", suggestions[0]['error_message'])
        
        # Invalid diet
        suggestions = get_meal_suggestions(["Breakfast"], ["InvalidDiet"])
        self.assertEqual(len(suggestions), 1)
        self.assertTrue(suggestions[0]['is_error'])
        self.assertIn("ERROR: No meals found", suggestions[0]['error_message'])
        
        # Valid category, diet not available for that category
        suggestions = get_meal_suggestions(["Breakfast"], ["Keto"])
        self.assertEqual(len(suggestions), 1)
        self.assertTrue(suggestions[0]['is_error'])
        self.assertIn("ERROR: No meals found", suggestions[0]['error_message'])


class TestMealPlannerCLI(unittest.TestCase):
    """Integration tests for the CLI interface."""
    
    def setUp(self):
        """Set up test environment."""
        self.script_path = os.path.join(os.path.dirname(__file__), 'solution.py')
    
    def run_cli(self, args):
        """Helper method to run CLI with given arguments."""
        cmd = [sys.executable, self.script_path] + args
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode, result.stdout.strip(), result.stderr.strip()
    
    def test_successful_single_suggestions(self):
        """Test successful meal suggestions with single category and diet."""
        # Test each category with compatible diets
        test_cases = [
            (["--category", "breakfast", "--diet", "general"], "Breakfast", "General"),
            (["--category", "lunch", "--diet", "vegetarian"], "Lunch", "Vegetarian"),
            (["--category", "dinner", "--diet", "vegan"], "Dinner", "Vegan"),
            (["--category", "snacks", "--diet", "healthy"], "Snacks", "Healthy"),
        ]
        
        for args, expected_category, expected_diet in test_cases:
            returncode, stdout, stderr = self.run_cli(args)
            self.assertEqual(returncode, 0, f"Command failed: {args}")
            self.assertIn("SUCCESS: here is your meal suggestion:", stdout, f"Unexpected output for {args}: {stdout}")
            self.assertIn(f"Category: {expected_category} - Diet: {expected_diet}", stdout)
            # Should have numbered list (at least "1. ")
            self.assertIn("1. ", stdout)
    
    def test_successful_multiple_categories(self):
        """Test successful suggestions with multiple categories."""
        returncode, stdout, stderr = self.run_cli([
            "--category", "breakfast,lunch,dinner", "--diet", "general"
        ])
        self.assertEqual(returncode, 0)
        # Check that we have 3 SUCCESS sections (one per category)
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        self.assertEqual(success_count, 3)
        # Check categories appear in order
        self.assertIn("Category: Breakfast - Diet: General", stdout)
        self.assertIn("Category: Lunch - Diet: General", stdout)
        self.assertIn("Category: Dinner - Diet: General", stdout)
    
    def test_successful_multiple_diets(self):
        """Test successful suggestions with multiple diets."""
        returncode, stdout, stderr = self.run_cli([
            "--category", "breakfast", "--diet", "general,vegan"
        ])
        self.assertEqual(returncode, 0)
        # Check that we have 2 SUCCESS sections (one per diet)
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        self.assertEqual(success_count, 2)
        self.assertIn("Category: Breakfast - Diet: General", stdout)
        self.assertIn("Category: Breakfast - Diet: Vegan", stdout)
    
    def test_successful_multiple_categories_and_diets(self):
        """Test successful suggestions with multiple categories and diets."""
        returncode, stdout, stderr = self.run_cli([
            "--category", "lunch,dinner,breakfast", "--diet", "vegan,general"
        ])
        self.assertEqual(returncode, 0)
        # Check that we have 6 SUCCESS sections (3 categories × 2 diets)
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        self.assertEqual(success_count, 6)
        
        # Check order: lunch-vegan, lunch-general, dinner-vegan, dinner-general, breakfast-vegan, breakfast-general
        self.assertIn("Category: Lunch - Diet: Vegan", stdout)
        self.assertIn("Category: Lunch - Diet: General", stdout)
        self.assertIn("Category: Dinner - Diet: Vegan", stdout)
        self.assertIn("Category: Dinner - Diet: General", stdout)
        self.assertIn("Category: Breakfast - Diet: Vegan", stdout)
        self.assertIn("Category: Breakfast - Diet: General", stdout)
    
    def test_error_missing_arguments(self):
        """Test error when required arguments are missing."""
        # No arguments
        returncode, stdout, stderr = self.run_cli([])
        self.assertEqual(returncode, 1)
        self.assertIn("ERROR: Invalid input. Please try again!", stdout)
        
        # Only category
        returncode, stdout, stderr = self.run_cli(["--category", "breakfast"])
        self.assertEqual(returncode, 1)
        self.assertIn("ERROR: Invalid input. Please try again!", stdout)
        
        # Only diet
        returncode, stdout, stderr = self.run_cli(["--diet", "general"])
        self.assertEqual(returncode, 1)
        self.assertIn("ERROR: Invalid input. Please try again!", stdout)
    
    def test_error_empty_inputs(self):
        """Test error when inputs are empty."""
        # Empty category
        returncode, stdout, stderr = self.run_cli(["--category", "", "--diet", "general"])
        self.assertEqual(returncode, 1)
        self.assertIn("ERROR: Empty input received. Please enter a valid choice.", stdout)
        
        # Empty diet
        returncode, stdout, stderr = self.run_cli(["--category", "breakfast", "--diet", ""])
        self.assertEqual(returncode, 1)
        self.assertIn("ERROR: Empty input received. Please enter a valid choice.", stdout)
        
        # Whitespace only
        returncode, stdout, stderr = self.run_cli(["--category", "   ", "--diet", "general"])
        self.assertEqual(returncode, 1)
        self.assertIn("ERROR: Empty input received. Please enter a valid choice.", stdout)
    
    def test_error_invalid_category(self):
        """Test error when category doesn't exist."""
        returncode, stdout, stderr = self.run_cli([
            "--category", "invalidcategory", "--diet", "general"
        ])
        self.assertEqual(returncode, 1)
        self.assertIn("ERROR: Meal category not found. Available categories:", stdout)
        self.assertIn("Breakfast, Lunch, Dinner, Snacks", stdout)
    
    def test_error_invalid_diet(self):
        """Test error when diet doesn't exist."""
        returncode, stdout, stderr = self.run_cli([
            "--category", "breakfast", "--diet", "invaliddiet"
        ])
        self.assertEqual(returncode, 1)
        self.assertIn("ERROR: Diet not found. Available options:", stdout)
    
    def test_error_no_meals_found(self):
        """Test error when no meals exist for category-diet combination."""
        # Keto is not available in Breakfast category
        returncode, stdout, stderr = self.run_cli([
            "--category", "breakfast", "--diet", "keto"
        ])
        self.assertEqual(returncode, 0)  # Program runs but shows error message
        self.assertIn("ERROR: No meals found for Breakfast with diet Keto", stdout)
    
    def test_mixed_valid_invalid_inputs(self):
        """Test behavior with mixed valid and invalid inputs."""
        # Valid category with invalid category
        returncode, stdout, stderr = self.run_cli([
            "--category", "breakfast,invalidcategory", "--diet", "general"
        ])
        self.assertEqual(returncode, 1)
        self.assertIn("ERROR: Meal category not found", stdout)
        
        # Valid diet with invalid diet
        returncode, stdout, stderr = self.run_cli([
            "--category", "breakfast", "--diet", "general,invaliddiet"
        ])
        self.assertEqual(returncode, 1)
        self.assertIn("ERROR: Diet not found", stdout)
    
    def test_case_insensitive_inputs(self):
        """Test that inputs are case-insensitive."""
        test_cases = [
            ["--category", "BREAKFAST", "--diet", "GENERAL"],
            ["--category", "lunch", "--diet", "vegetarian"],
            ["--category", "Dinner", "--diet", "Vegan"],
            ["--category", "snacks", "--diet", "HEALTHY"],
        ]
        
        for args in test_cases:
            returncode, stdout, stderr = self.run_cli(args)
            self.assertEqual(returncode, 0, f"Case insensitive test failed for: {args}")
            self.assertIn("SUCCESS: here is your meal suggestion:", stdout)
    
    def test_whitespace_handling(self):
        """Test handling of whitespace in inputs."""
        returncode, stdout, stderr = self.run_cli([
            "--category", " breakfast , lunch ", "--diet", " general , vegan "
        ])
        self.assertEqual(returncode, 0)
        # Should have 4 SUCCESS sections (2 categories × 2 diets)
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        self.assertEqual(success_count, 4)
    
    def test_all_categories_all_diets(self):
        """Test suggestions for all available categories and diets."""
        all_categories = "breakfast,lunch,dinner,snacks"
        all_diets = "general,vegetarian,vegan,keto,gluten-free,low-carb,healthy,indulgent"
        
        returncode, stdout, stderr = self.run_cli([
            "--category", all_categories, "--diet", all_diets
        ])
        self.assertEqual(returncode, 0)
        
        # Count successful vs error messages
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        error_count = stdout.count("ERROR: No meals found")
        
        # Verify we get 32 results total (4 categories × 8 diets) - some will be errors for unavailable combinations
        self.assertEqual(success_count + error_count, 32)


class TestMealPlannerEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""
    
    def setUp(self):
        """Set up test environment."""
        self.script_path = os.path.join(os.path.dirname(__file__), 'solution.py')
    
    def run_cli(self, args):
        """Helper method to run CLI with given arguments."""
        cmd = [sys.executable, self.script_path] + args
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode, result.stdout.strip(), result.stderr.strip()
    
    def test_duplicate_categories(self):
        """Test behavior with duplicate categories."""
        returncode, stdout, stderr = self.run_cli([
            "--category", "breakfast,breakfast,lunch", "--diet", "general"
        ])
        self.assertEqual(returncode, 0)
        # Should process duplicates - 3 SUCCESS sections
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        self.assertEqual(success_count, 3)
    
    def test_duplicate_diets(self):
        """Test behavior with duplicate diets."""
        returncode, stdout, stderr = self.run_cli([
            "--category", "breakfast", "--diet", "general,general,vegan"
        ])
        self.assertEqual(returncode, 0)
        # Should process duplicates - 3 SUCCESS sections 
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        self.assertEqual(success_count, 3)
    
    def test_comma_variations(self):
        """Test different comma usage patterns."""
        test_cases = [
            "breakfast,lunch",  # Normal
            "breakfast, lunch",  # Space after comma
            "breakfast ,lunch",  # Space before comma
            "breakfast , lunch",  # Spaces around comma
            ",breakfast,lunch,",  # Leading and trailing commas
            "breakfast,,lunch",  # Double comma
        ]
        
        for categories in test_cases:
            returncode, stdout, stderr = self.run_cli([
                "--category", categories, "--diet", "general"
            ])
            # Should handle gracefully - at least not crash
            self.assertIn(returncode, [0, 1])
    
    def test_very_long_input(self):
        """Test with very long input strings."""
        long_categories = ",".join(["breakfast"] * 100)
        returncode, stdout, stderr = self.run_cli([
            "--category", long_categories, "--diet", "general"
        ])
        self.assertEqual(returncode, 0)
        # Should get 100 SUCCESS sections
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        self.assertEqual(success_count, 100)
    
    def test_special_characters(self):
        """Test handling of special characters in input."""
        special_cases = [
            "breakfast;lunch",  # Semicolon instead of comma
            "breakfast|lunch",  # Pipe character
            "breakfast\nlunch",  # Newline character
            "breakfast\tlunch",  # Tab character
        ]
        
        for categories in special_cases:
            returncode, stdout, stderr = self.run_cli([
                "--category", categories, "--diet", "general"
            ])
            # Should either work or show appropriate error
            self.assertIn(returncode, [0, 1])


class TestMealDataIntegrity(unittest.TestCase):
    """Test the integrity and completeness of meal data."""
    
    def test_meal_data_structure(self):
        """Test that meal_data has the expected structure."""
        expected_categories = ["Breakfast", "Lunch", "Dinner", "Snacks"]
        self.assertEqual(list(meal_data.keys()), expected_categories)
        
        # Each category should have at least one diet
        for category in expected_categories:
            self.assertIsInstance(meal_data[category], dict)
            self.assertGreater(len(meal_data[category]), 0)
    
    def test_meal_data_content(self):
        """Test that meal data contains expected content."""
        for category, diets in meal_data.items():
            for diet, meals in diets.items():
                # Each diet should have a list of meals
                self.assertIsInstance(meals, list)
                self.assertGreater(len(meals), 0, f"No meals found for {category}-{diet}")
                
                # Each meal should be a non-empty string
                for meal in meals:
                    self.assertIsInstance(meal, str)
                    self.assertGreater(len(meal.strip()), 0)
    
    def test_available_diets(self):
        """Test that all mentioned diets are available somewhere."""
        expected_diets = {
            "General", "Vegetarian", "Vegan", "Keto", 
            "Gluten-free", "Low-carb", "Healthy", "Indulgent"
        }
        
        available_diets = set()
        for category_meals in meal_data.values():
            available_diets.update(category_meals.keys())
        
        # All expected diets should be available somewhere
        self.assertTrue(expected_diets.issubset(available_diets))


if __name__ == "__main__":
    # Run all tests with detailed output
    unittest.main(verbosity=2)