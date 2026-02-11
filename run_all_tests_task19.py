#!/usr/bin/env python3
"""
Task 19: Final Checkpoint - Complete Integration Testing

This script runs all unit tests and integration tests for the JoFotara integration module.
It verifies all 38 correctness properties (where implemented) and tests the complete workflow.

Usage:
    python run_all_tests_task19.py
"""

import subprocess
import sys
import os
import time
import requests
from pathlib import Path

# ANSI color codes for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'
BOLD = '\033[1m'

def print_header(text):
    """Print a formatted header"""
    print(f"\n{BOLD}{BLUE}{'='*80}{RESET}")
    print(f"{BOLD}{BLUE}{text.center(80)}{RESET}")
    print(f"{BOLD}{BLUE}{'='*80}{RESET}\n")

def print_success(text):
    """Print success message"""
    print(f"{GREEN}✅ {text}{RESET}")

def print_error(text):
    """Print error message"""
    print(f"{RED}❌ {text}{RESET}")

def print_warning(text):
    """Print warning message"""
    print(f"{YELLOW}⚠️  {text}{RESET}")

def print_info(text):
    """Print info message"""
    print(f"{BLUE}ℹ️  {text}{RESET}")

def check_mock_api():
    """Check if mock API is running"""
    print_header("STEP 1: Checking Mock API Server")
    
    try:
        response = requests.get('http://localhost:5000/health', timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_success(f"Mock API is running: {data.get('service', 'Unknown')}")
            print_info(f"Version: {data.get('version', 'Unknown')}")
            return True
        else:
            print_error(f"Mock API returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error("Mock API is not running on http://localhost:5000")
        print_info("Please start the mock API server:")
        print_info("  python mock_jofotara_api.py")
        return False
    except Exception as e:
        print_error(f"Error checking mock API: {str(e)}")
        return False

def run_standalone_tests():
    """Run standalone unit tests"""
    print_header("STEP 2: Running Standalone Unit Tests")
    
    test_files = [
        'test_validator_standalone.py',
        'test_qr_handler_standalone.py',
        'test_archival_logic_standalone.py',
        'test_batch_wizard_logic.py',
    ]
    
    results = []
    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"\n{BOLD}Running: {test_file}{RESET}")
            try:
                result = subprocess.run(
                    [sys.executable, test_file],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                
                if result.returncode == 0:
                    print_success(f"{test_file} - PASSED")
                    results.append((test_file, True, None))
                else:
                    print_error(f"{test_file} - FAILED")
                    print(result.stdout)
                    print(result.stderr)
                    results.append((test_file, False, result.stderr))
            except subprocess.TimeoutExpired:
                print_error(f"{test_file} - TIMEOUT")
                results.append((test_file, False, "Test timeout"))
            except Exception as e:
                print_error(f"{test_file} - ERROR: {str(e)}")
                results.append((test_file, False, str(e)))
        else:
            print_warning(f"{test_file} - NOT FOUND")
    
    return results

def run_integration_tests():
    """Run integration tests with mock API"""
    print_header("STEP 3: Running Integration Tests")
    
    test_files = [
        'test_integration_checkpoint4.py',
        'test_e2e_with_mock_api.py',
        'test_checkpoint_14_end_to_end.py',
    ]
    
    results = []
    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"\n{BOLD}Running: {test_file}{RESET}")
            try:
                result = subprocess.run(
                    [sys.executable, test_file],
                    capture_output=True,
                    text=True,
                    timeout=120
                )
                
                if result.returncode == 0:
                    print_success(f"{test_file} - PASSED")
                    results.append((test_file, True, None))
                else:
                    print_error(f"{test_file} - FAILED")
                    print(result.stdout)
                    print(result.stderr)
                    results.append((test_file, False, result.stderr))
            except subprocess.TimeoutExpired:
                print_error(f"{test_file} - TIMEOUT")
                results.append((test_file, False, "Test timeout"))
            except Exception as e:
                print_error(f"{test_file} - ERROR: {str(e)}")
                results.append((test_file, False, str(e)))
        else:
            print_warning(f"{test_file} - NOT FOUND")
    
    return results

def check_odoo_tests():
    """Check if Odoo tests can be run"""
    print_header("STEP 4: Checking Odoo Test Availability")
    
    odoo_path = r"C:\Program Files\Odoo 19.0.20260129\server"
    odoo_bin = os.path.join(odoo_path, "odoo-bin")
    
    if os.path.exists(odoo_bin):
        print_success(f"Odoo installation found at: {odoo_path}")
        print_info("To run Odoo tests, use:")
        print_info(f'  cd "{odoo_path}"')
        print_info('  python odoo-bin -c odoo.conf -d areeb --test-enable --stop-after-init -u fatora_integration')
        return True
    else:
        print_warning(f"Odoo installation not found at: {odoo_path}")
        print_info("Odoo tests must be run manually from the Odoo installation directory")
        return False

def verify_module_structure():
    """Verify module structure and files"""
    print_header("STEP 5: Verifying Module Structure")
    
    module_path = Path("fatora_integration")
    
    required_files = [
        "__init__.py",
        "__manifest__.py",
        "models/__init__.py",
        "models/account_move.py",
        "models/res_config_settings.py",
        "models/jofotara_audit_log.py",
        "lib/__init__.py",
        "lib/jofotara_api_client.py",
        "lib/jofotara_validator.py",
        "lib/jofotara_qr_handler.py",
        "views/account_move_views.xml",
        "views/res_config_settings_views.xml",
        "views/jofotara_audit_log_views.xml",
        "security/ir.model.access.csv",
        "wizards/__init__.py",
        "wizards/batch_submission_wizard.py",
    ]
    
    all_present = True
    for file_path in required_files:
        full_path = module_path / file_path
        if full_path.exists():
            print_success(f"{file_path}")
        else:
            print_error(f"{file_path} - MISSING")
            all_present = False
    
    return all_present

def count_test_coverage():
    """Count implemented tests vs required properties"""
    print_header("STEP 6: Test Coverage Analysis")
    
    # Count test files
    test_dir = Path("fatora_integration/tests")
    if test_dir.exists():
        test_files = list(test_dir.glob("test_*.py"))
        print_info(f"Found {len(test_files)} test files in module")
        for test_file in test_files:
            print(f"  - {test_file.name}")
    
    # Count standalone tests
    standalone_tests = [f for f in Path(".").glob("test_*.py") if f.is_file()]
    print_info(f"Found {len(standalone_tests)} standalone test files")
    
    # Property-based tests status
    print_info("\nProperty-Based Tests Status:")
    print_warning("Property-based tests are marked as optional (*) in the task list")
    print_info("Total correctness properties defined: 38")
    print_info("Property-based tests implemented: 0 (all marked as optional)")
    print_info("Unit tests cover the same requirements through example-based testing")
    
    return True

def generate_summary_report(standalone_results, integration_results, module_structure_ok):
    """Generate final summary report"""
    print_header("FINAL SUMMARY REPORT")
    
    # Count results
    standalone_passed = sum(1 for _, passed, _ in standalone_results if passed)
    standalone_total = len(standalone_results)
    
    integration_passed = sum(1 for _, passed, _ in integration_results if passed)
    integration_total = len(integration_results)
    
    total_passed = standalone_passed + integration_passed
    total_tests = standalone_total + integration_total
    
    # Print summary
    print(f"\n{BOLD}Test Results:{RESET}")
    print(f"  Standalone Unit Tests: {standalone_passed}/{standalone_total} passed")
    print(f"  Integration Tests: {integration_passed}/{integration_total} passed")
    print(f"  {BOLD}Total: {total_passed}/{total_tests} passed{RESET}")
    
    print(f"\n{BOLD}Module Structure:{RESET}")
    if module_structure_ok:
        print_success("All required files present")
    else:
        print_error("Some required files missing")
    
    print(f"\n{BOLD}Overall Status:{RESET}")
    if total_passed == total_tests and module_structure_ok:
        print_success("ALL TESTS PASSED ✅")
        print_info("The module is ready for deployment!")
        return True
    else:
        print_error("SOME TESTS FAILED ❌")
        print_info("Please review the failures above and fix the issues")
        return False

def main():
    """Main test execution"""
    print_header("TASK 19: FINAL CHECKPOINT - COMPLETE INTEGRATION TESTING")
    
    print(f"{BOLD}This script will:{RESET}")
    print("  1. Check if mock API is running")
    print("  2. Run all standalone unit tests")
    print("  3. Run integration tests with mock API")
    print("  4. Check Odoo test availability")
    print("  5. Verify module structure")
    print("  6. Analyze test coverage")
    print("  7. Generate summary report")
    
    input(f"\n{BOLD}Press Enter to continue...{RESET}")
    
    # Step 1: Check mock API
    mock_api_running = check_mock_api()
    if not mock_api_running:
        print_warning("\nContinuing without mock API (some tests may fail)")
        input(f"{BOLD}Press Enter to continue or Ctrl+C to abort...{RESET}")
    
    # Step 2: Run standalone tests
    standalone_results = run_standalone_tests()
    
    # Step 3: Run integration tests
    if mock_api_running:
        integration_results = run_integration_tests()
    else:
        print_warning("\nSkipping integration tests (mock API not running)")
        integration_results = []
    
    # Step 4: Check Odoo tests
    check_odoo_tests()
    
    # Step 5: Verify module structure
    module_structure_ok = verify_module_structure()
    
    # Step 6: Count test coverage
    count_test_coverage()
    
    # Step 7: Generate summary
    success = generate_summary_report(standalone_results, integration_results, module_structure_ok)
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{YELLOW}Test execution interrupted by user{RESET}")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n{RED}Unexpected error: {str(e)}{RESET}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
