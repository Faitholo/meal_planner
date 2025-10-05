#!/usr/bin/env python3
"""
Pytest runner script for the Meal Plan Application.

This script runs all pytest tests with enhanced reporting and coverage options.
"""

import subprocess
import sys
import os


def run_pytest_tests():
    """Run all pytest tests with comprehensive reporting."""
    
    # Change to the script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    print("🧪 Running Meal Planner Tests with pytest")
    print("=" * 60)
    
    # Basic pytest command
    pytest_cmd = [
        "python3", "-m", "pytest", 
        "test_meal_planner_pytest.py",
        "-v",  # Verbose output
        "--tb=short",  # Short traceback
        "--durations=10",  # Show 10 slowest tests
    ]
    
    try:
        # Run the tests
        result = subprocess.run(pytest_cmd, capture_output=False, text=True)
        
        print("\n" + "=" * 60)
        print("PYTEST SUMMARY")
        print("=" * 60)
        
        if result.returncode == 0:
            print("✅ All tests passed successfully!")
            print("🎉 pytest execution completed without errors")
        else:
            print("❌ Some tests failed or encountered errors")
            print(f"Exit code: {result.returncode}")
        
        return result.returncode == 0
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running pytest: {e}")
        return False
    except FileNotFoundError:
        print("❌ pytest not found. Please install pytest first:")
        print("   sudo apt install python3-pytest")
        return False


def run_with_coverage():
    """Run tests with coverage reporting (if available)."""
    
    print("\n🔍 Attempting to run tests with coverage...")
    
    # Check if coverage is available
    try:
        subprocess.run(["python3", "-c", "import coverage"], 
                      capture_output=True, check=True)
        
        coverage_cmd = [
            "python3", "-m", "coverage", "run", 
            "--source=.", 
            "-m", "pytest", "test_meal_planner_pytest.py", "-v"
        ]
        
        result = subprocess.run(coverage_cmd, capture_output=False)
        
        if result.returncode == 0:
            print("\n📊 Generating coverage report...")
            subprocess.run(["python3", "-m", "coverage", "report", "-m"])
            subprocess.run(["python3", "-m", "coverage", "html"])
            print("📄 HTML coverage report generated in htmlcov/")
        
        return result.returncode == 0
        
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("ℹ️  Coverage module not available. Running tests without coverage.")
        return run_pytest_tests()


def main():
    """Main function to run tests."""
    
    if len(sys.argv) > 1 and sys.argv[1] == "--coverage":
        success = run_with_coverage()
    else:
        success = run_pytest_tests()
    
    # Additional information
    print("\n" + "=" * 60)
    print("PYTEST FEATURES USED:")
    print("=" * 60)
    print("✓ Parametrized tests for comprehensive coverage")
    print("✓ Fixtures for setup and test organization") 
    print("✓ Class-based test organization")
    print("✓ Detailed assertion messages")
    print("✓ Performance and edge case testing")
    print("✓ Automatic test discovery")
    
    print("\nTo run specific test categories:")
    print("  python3 -m pytest test_meal_planner_pytest.py::TestCLIInterface -v")
    print("  python3 -m pytest test_meal_planner_pytest.py::TestEdgeCases -v")
    print("  python3 -m pytest -k 'test_multiple' -v")
    
    print("\nTo run with coverage:")
    print("  python3 run_pytest.py --coverage")
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()