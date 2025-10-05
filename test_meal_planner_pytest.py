import pytest
import sys
import subprocess
import os
import random
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from solution import (
    normalize_input, parse_list_input, validate_categories, validate_diets,
    get_meal_suggestions, meal_data
)

@pytest.fixture
def script_path():
    """Fixture providing the path to the solution script."""
    return os.path.join(os.path.dirname(__file__), 'solution.py')

@pytest.fixture
def cli_runner(script_path):
    """Fixture providing a CLI runner function."""
    def run_cli(args):
        """Helper method to run CLI with given arguments."""
        cmd = [sys.executable, script_path] + args
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode, result.stdout.strip(), result.stderr.strip()
    return run_cli

@pytest.fixture(autouse=True)
def reset_random_seed():
    """Reset random seed for reproducible test results."""
    random.seed(42)


class TestInputProcessing:
    """Test input processing functions."""
    
    @pytest.mark.parametrize("input_value,expected", [
        ("breakfast", "Breakfast"),
        ("LUNCH", "Lunch"),
        ("dinner", "Dinner"),
        ("  snacks  ", "Snacks"),
        ("vegan", "Vegan"),
        ("GENERAL", "General"),
    ])
    def test_normalize_input(self, input_value, expected):
        """Test input normalization function with various inputs."""
        assert normalize_input(input_value) == expected
    
    @pytest.mark.parametrize("input_string,expected", [
        ("breakfast,lunch", ["Breakfast", "Lunch"]),
        ("vegan, vegetarian", ["Vegan", "Vegetarian"]),
        ("dinner", ["Dinner"]),
        ("", []),
        ("   ", []),
        (None, []),
        (" breakfast , lunch , dinner ", ["Breakfast", "Lunch", "Dinner"]),
        ("breakfast,,lunch", ["Breakfast", "Lunch"]),
    ])
    def test_parse_list_input(self, input_string, expected):
        """Test parsing of comma-separated input."""
        assert parse_list_input(input_string) == expected
    
    @pytest.mark.parametrize("categories,should_be_valid", [
        (["Breakfast"], True),
        (["Breakfast", "Lunch", "Dinner"], True),
        (["InvalidCategory"], False),
        (["Breakfast", "InvalidCategory"], False),
    ])
    def test_validate_categories(self, categories, should_be_valid):
        """Test category validation."""
        valid, error = validate_categories(categories)
        assert valid == should_be_valid
        if should_be_valid:
            assert error is None
        else:
            assert "ERROR: Meal category not found. Available categories: Breakfast, Lunch, Dinner, Snacks." in error
    
    @pytest.mark.parametrize("diets,should_be_valid", [
        (["General"], True),
        (["Vegan", "Vegetarian"], True),
        (["InvalidDiet"], False),
        (["General", "InvalidDiet"], False),
    ])
    def test_validate_diets(self, diets, should_be_valid):
        """Test diet validation."""
        valid, error = validate_diets(diets)
        assert valid == should_be_valid
        if should_be_valid:
            assert error is None
        else:
            assert "ERROR: Diet not found. Available options: General, Vegetarian, Vegan, Keto, Gluten-free, Low-carb, Healthy, Indulgent." in error


class TestMealSuggestions:
    """Test meal suggestion generation."""
    
    def test_single_category_single_diet(self):
        """Test meal suggestions for single category and diet."""
        suggestions = get_meal_suggestions(["Breakfast"], ["General"])
        assert len(suggestions) == 1
        assert not suggestions[0]['is_error']
        assert suggestions[0]['category'] == "Breakfast"
        assert suggestions[0]['diet'] == "General"
        assert suggestions[0]['meals'] == meal_data["Breakfast"]["General"]
    
    def test_multiple_categories_single_diet(self):
        """Test meal suggestions for multiple categories, single diet."""
        suggestions = get_meal_suggestions(["Breakfast", "Lunch"], ["General"])
        assert len(suggestions) == 2
        for suggestion in suggestions:
            assert not suggestion['is_error']
            assert suggestion['diet'] == "General"
    
    def test_single_category_multiple_diets(self):
        """Test meal suggestions for single category, multiple diets."""
        suggestions = get_meal_suggestions(["Breakfast"], ["General", "Vegan"])
        assert len(suggestions) == 2
        assert suggestions[0]['diet'] == "General"
        assert suggestions[1]['diet'] == "Vegan"
    
    def test_multiple_categories_multiple_diets(self):
        """Test meal suggestions for multiple categories and diets."""
        suggestions = get_meal_suggestions(["Breakfast", "Lunch"], ["General", "Vegan"])
        assert len(suggestions) == 4 
    
    @pytest.mark.parametrize("categories,diets,expected_errors", [
        (["InvalidCategory"], ["General"], 1),
        (["Breakfast"], ["InvalidDiet"], 1),
        (["Breakfast"], ["Keto"], 1),  
    ])
    
    def test_invalid_combinations(self, categories, diets, expected_errors):
        """Test meal suggestions for invalid category-diet combinations."""
        suggestions = get_meal_suggestions(categories, diets)
        error_count = sum(1 for s in suggestions if s['is_error'])
        assert error_count == expected_errors
        for suggestion in suggestions:
            if suggestion['is_error']:
                assert "ERROR: No meals found" in suggestion['error_message']


class TestCLIInterface:
    """Test the CLI interface."""
    
    @pytest.mark.parametrize("args,expected_category,expected_diet", [
        (["--category", "breakfast", "--diet", "general"], "Breakfast", "General"),
        (["--category", "lunch", "--diet", "vegetarian"], "Lunch", "Vegetarian"),
        (["--category", "dinner", "--diet", "vegan"], "Dinner", "Vegan"),
        (["--category", "snacks", "--diet", "healthy"], "Snacks", "Healthy"),
    ])
    def test_successful_single_suggestions(self, cli_runner, args, expected_category, expected_diet):
        """Test successful meal suggestions with single category and diet."""
        returncode, stdout, stderr = cli_runner(args)
        assert returncode == 0, f"Command failed: {args}"
        assert "SUCCESS: here is your meal suggestion:" in stdout
        assert f"Category: {expected_category} - Diet: {expected_diet}" in stdout
        assert "1. " in stdout
    
    def test_multiple_categories(self, cli_runner):
        """Test successful suggestions with multiple categories."""
        returncode, stdout, stderr = cli_runner([
            "--category", "breakfast,lunch,dinner", "--diet", "general"
        ])
        assert returncode == 0
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        assert success_count == 3
        
        breakfast_pos = stdout.find("Category: Breakfast - Diet: General")
        lunch_pos = stdout.find("Category: Lunch - Diet: General")
        dinner_pos = stdout.find("Category: Dinner - Diet: General")
        
        assert breakfast_pos != -1, "Breakfast category not found in output"
        assert lunch_pos != -1, "Lunch category not found in output"  
        assert dinner_pos != -1, "Dinner category not found in output"
        
        assert breakfast_pos < lunch_pos, "Breakfast should appear before Lunch in output"
        assert lunch_pos < dinner_pos, "Lunch should appear before Dinner in output"
    
    def test_multiple_diets(self, cli_runner):
        """Test successful suggestions with multiple diets."""
        returncode, stdout, stderr = cli_runner([
            "--category", "breakfast", "--diet", "general,vegan"
        ])
        assert returncode == 0
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        assert success_count == 2
        
        general_pos = stdout.find("Category: Breakfast - Diet: General")
        vegan_pos = stdout.find("Category: Breakfast - Diet: Vegan")
        
        assert general_pos != -1, "General diet not found in output"
        assert vegan_pos != -1, "Vegan diet not found in output"
        
        assert general_pos < vegan_pos, "General diet should appear before Vegan diet in output"
    
    def test_multiple_categories_and_diets(self, cli_runner):
        """Test successful suggestions with multiple categories and diets."""
        returncode, stdout, stderr = cli_runner([
            "--category", "lunch,dinner,breakfast", "--diet", "vegan,general"
        ])
        assert returncode == 0
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        assert success_count == 6
        
        lunch_vegan_pos = stdout.find("Category: Lunch - Diet: Vegan")
        lunch_general_pos = stdout.find("Category: Lunch - Diet: General")
        dinner_vegan_pos = stdout.find("Category: Dinner - Diet: Vegan")
        dinner_general_pos = stdout.find("Category: Dinner - Diet: General")
        breakfast_vegan_pos = stdout.find("Category: Breakfast - Diet: Vegan")
        breakfast_general_pos = stdout.find("Category: Breakfast - Diet: General")
        
        assert lunch_vegan_pos != -1, "Lunch-Vegan combination not found"
        assert lunch_general_pos != -1, "Lunch-General combination not found"
        assert dinner_vegan_pos != -1, "Dinner-Vegan combination not found"
        assert dinner_general_pos != -1, "Dinner-General combination not found"
        assert breakfast_vegan_pos != -1, "Breakfast-Vegan combination not found"
        assert breakfast_general_pos != -1, "Breakfast-General combination not found"
        
        assert lunch_vegan_pos < dinner_vegan_pos, "Lunch should appear before Dinner"
        assert lunch_general_pos < dinner_general_pos, "Lunch should appear before Dinner"
        assert dinner_vegan_pos < breakfast_vegan_pos, "Dinner should appear before Breakfast"
        assert dinner_general_pos < breakfast_general_pos, "Dinner should appear before Breakfast"
        
        assert lunch_vegan_pos < lunch_general_pos, "Vegan should appear before General for Lunch"
        assert dinner_vegan_pos < dinner_general_pos, "Vegan should appear before General for Dinner"
        assert breakfast_vegan_pos < breakfast_general_pos, "Vegan should appear before General for Breakfast"
    
    def test_output_order_edge_case(self, cli_runner):
        """Test output order with a different category and diet arrangement."""
        returncode, stdout, stderr = cli_runner([
            "--category", "snacks,breakfast", "--diet", "healthy,general,vegan"
        ])
        assert returncode == 0
        
        snacks_pos = stdout.find("Category: Snacks")
        breakfast_pos = stdout.find("Category: Breakfast")
        assert snacks_pos != -1 and breakfast_pos != -1
        assert snacks_pos < breakfast_pos, "Snacks should appear before Breakfast in output"
        
        snacks_healthy_pos = stdout.find("Category: Snacks - Diet: Healthy")
        snacks_general_pos = stdout.find("Category: Snacks - Diet: General") 
        breakfast_healthy_pos = stdout.find("Category: Breakfast - Diet: Healthy")
        breakfast_general_pos = stdout.find("Category: Breakfast - Diet: General")
        breakfast_vegan_pos = stdout.find("Category: Breakfast - Diet: Vegan")
        
        if snacks_healthy_pos != -1 and snacks_general_pos != -1:
            assert snacks_healthy_pos < snacks_general_pos, "Healthy should appear before General for Snacks"
        
        valid_breakfast_positions = [pos for pos in [breakfast_healthy_pos, breakfast_general_pos, breakfast_vegan_pos] if pos != -1]
        if len(valid_breakfast_positions) > 1:
            assert valid_breakfast_positions == sorted(valid_breakfast_positions), "Breakfast diets should appear in requested order"


class TestCLIErrorHandling:
    """Test CLI error handling."""
    
    @pytest.mark.parametrize("args,expected_error", [
        ([], "ERROR: Invalid input. Please try again!"),
        (["--category", "breakfast"], "ERROR: Invalid input. Please try again!"),
        (["--diet", "general"], "ERROR: Invalid input. Please try again!"),
    ])
    def test_missing_arguments(self, cli_runner, args, expected_error):
        """Test error when required arguments are missing."""
        returncode, stdout, stderr = cli_runner(args)
        assert returncode == 1
        assert expected_error in stdout
    
    @pytest.mark.parametrize("args", [
        ["--category", "", "--diet", "general"],
        ["--category", "breakfast", "--diet", ""],
        ["--category", "   ", "--diet", "general"],
    ])
    def test_empty_inputs(self, cli_runner, args):
        """Test error when inputs are empty."""
        returncode, stdout, stderr = cli_runner(args)
        assert returncode == 1
        assert "ERROR: Empty input received. Please enter a valid choice." in stdout
    
    def test_invalid_category(self, cli_runner):
        """Test error when category doesn't exist."""
        returncode, stdout, stderr = cli_runner([
            "--category", "invalidcategory", "--diet", "general"
        ])
        assert returncode == 1
        assert "ERROR: Meal category not found. Available categories: Breakfast, Lunch, Dinner, Snacks." in stdout
    
    def test_invalid_diet(self, cli_runner):
        """Test error when diet doesn't exist."""
        returncode, stdout, stderr = cli_runner([
            "--category", "breakfast", "--diet", "invaliddiet"
        ])
        assert returncode == 1
        assert "ERROR: Diet not found. Available options: General, Vegetarian, Vegan, Keto, Gluten-free, Low-carb, Healthy, Indulgent." in stdout
    
    def test_no_meals_found(self, cli_runner):
        """Test error when no meals exist for category-diet combination."""
        returncode, stdout, stderr = cli_runner([
            "--category", "breakfast", "--diet", "keto"
        ])
        assert returncode == 0
        assert "ERROR: No meals found for Breakfast with diet Keto" in stdout
    
    @pytest.mark.parametrize("args,expected_error", [
        (["--category", "breakfast,invalidcategory", "--diet", "general"], "ERROR: Meal category not found. Available categories: Breakfast, Lunch, Dinner, Snacks."),
        (["--category", "breakfast", "--diet", "general,invaliddiet"], "ERROR: Diet not found. Available options: General, Vegetarian, Vegan, Keto, Gluten-free, Low-carb, Healthy, Indulgent."),
    ])
    def test_mixed_valid_invalid_inputs(self, cli_runner, args, expected_error):
        """Test behavior with mixed valid and invalid inputs."""
        returncode, stdout, stderr = cli_runner(args)
        assert returncode == 1
        assert expected_error in stdout


class TestCLIInputFlexibility:
    """Test CLI input flexibility and edge cases."""
    
    @pytest.mark.parametrize("args", [
        ["--category", "BREAKFAST", "--diet", "GENERAL"],
        ["--category", "lunch", "--diet", "vegetarian"],
        ["--category", "Dinner", "--diet", "Vegan"],
        ["--category", "snacks", "--diet", "HEALTHY"],
    ])
    def test_case_insensitive_inputs(self, cli_runner, args):
        """Test that inputs are case-insensitive."""
        returncode, stdout, stderr = cli_runner(args)
        assert returncode == 0, f"Case insensitive test failed for: {args}"
        assert "SUCCESS: here is your meal suggestion:" in stdout
    
    def test_whitespace_handling(self, cli_runner):
        """Test handling of whitespace in inputs."""
        returncode, stdout, stderr = cli_runner([
            "--category", " breakfast , lunch ", "--diet", " general , vegan "
        ])
        assert returncode == 0
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        assert success_count == 4
    
    def test_comprehensive_categories_and_diets(self, cli_runner):
        """Test suggestions for all available categories and diets."""
        all_categories = "breakfast,lunch,dinner,snacks"
        all_diets = "general,vegetarian,vegan,keto,gluten-free,low-carb,healthy,indulgent"
        
        returncode, stdout, stderr = cli_runner([
            "--category", all_categories, "--diet", all_diets
        ])
        assert returncode == 0
        
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        error_count = stdout.count("ERROR: No meals found")
        
        assert success_count + error_count == 32


class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_duplicate_categories(self, cli_runner):
        """Test behavior with duplicate categories."""
        returncode, stdout, stderr = cli_runner([
            "--category", "breakfast,breakfast,lunch", "--diet", "general"
        ])
        assert returncode == 0
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        assert success_count == 3 
    
    def test_duplicate_diets(self, cli_runner):
        """Test behavior with duplicate diets."""
        returncode, stdout, stderr = cli_runner([
            "--category", "breakfast", "--diet", "general,general,vegan"
        ])
        assert returncode == 0
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        assert success_count == 3
    
    @pytest.mark.parametrize("categories", [
        "breakfast,lunch",
        "breakfast, lunch", 
        "breakfast ,lunch",
        "breakfast , lunch",
        ",breakfast,lunch,",
        "breakfast,,lunch",
    ])
    def test_comma_variations(self, cli_runner, categories):
        """Test different comma usage patterns."""
        returncode, stdout, stderr = cli_runner([
            "--category", categories, "--diet", "general"
        ])
        assert returncode in [0, 1]
        
        if returncode == 0:
            success_count = stdout.count("SUCCESS: here is your meal suggestion:")
            assert success_count >= 1, "Should have at least one successful result"
    
    def test_very_long_input(self, cli_runner):
        """Test with very long input strings."""
        long_categories = ",".join(["breakfast"] * 50)
        returncode, stdout, stderr = cli_runner([
            "--category", long_categories, "--diet", "general"
        ])
        assert returncode == 0
        success_count = stdout.count("SUCCESS: here is your meal suggestion:")
        assert success_count == 50
    
    @pytest.mark.parametrize("categories", [
        "breakfast;lunch",
        "breakfast|lunch", 
        "breakfast\tlunch",
    ])
    def test_special_characters(self, cli_runner, categories):
        """Test handling of special characters in input - should fail with category not found error."""
        returncode, stdout, stderr = cli_runner([
            "--category", categories, "--diet", "general"
        ])
        assert returncode == 1, f"Expected non-zero exit code for invalid delimiter in: {categories}"
        assert "ERROR: Meal category not found. Available categories: Breakfast, Lunch, Dinner, Snacks." in stdout, f"Expected category not found error for: {categories}"


class TestDataIntegrity:
    """Test the integrity and completeness of meal data."""
    
    def test_meal_data_structure(self):
        """Test that meal_data has the expected structure."""
        expected_categories = ["Breakfast", "Lunch", "Dinner", "Snacks"]
        assert list(meal_data.keys()) == expected_categories
        
        for category in expected_categories:
            assert isinstance(meal_data[category], dict)
            assert len(meal_data[category]) > 0
    
    @pytest.mark.parametrize("category", ["Breakfast", "Lunch", "Dinner", "Snacks"])
    def test_meal_data_content_per_category(self, category):
        """Test that each category contains expected content."""
        diets = meal_data[category]
        for diet, meals in diets.items():
            assert isinstance(meals, list), f"Meals for {category}-{diet} should be a list"
            assert len(meals) > 0, f"No meals found for {category}-{diet}"
            
            for meal in meals:
                assert isinstance(meal, str), f"Meal should be string in {category}-{diet}"
                assert len(meal.strip()) > 0, f"Empty meal found in {category}-{diet}"
    
    def test_available_diets_coverage(self):
        """Test that all mentioned diets are available somewhere."""
        expected_diets = {
            "General", "Vegetarian", "Vegan", "Keto", 
            "Gluten-free", "Low-carb", "Healthy", "Indulgent"
        }
        
        available_diets = set()
        for category_meals in meal_data.values():
            available_diets.update(category_meals.keys())
        
        assert expected_diets.issubset(available_diets), f"Missing diets: {expected_diets - available_diets}"


class TestPerformance:
    """Test performance characteristics."""
    
    def test_large_input_performance(self, cli_runner):
        """Test performance with reasonably large inputs."""
        all_categories = "breakfast,lunch,dinner,snacks"
        all_diets = "general,vegetarian,vegan,keto,gluten-free,low-carb,healthy,indulgent"
        
        returncode, stdout, stderr = cli_runner([
            "--category", all_categories, "--diet", all_diets
        ])
        assert returncode == 0
    
    def test_function_call_performance(self):
        """Test performance of core functions."""
        categories = ["Breakfast", "Lunch", "Dinner"] * 10
        diets = ["General", "Vegan"] * 10
        
        suggestions = get_meal_suggestions(categories, diets)
        assert len(suggestions) == 600


if __name__ == "__main__":
    pytest.main([__file__, "-v"])