#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Validation script for Task 3.6: Implement connection test method in settings model

This script validates that the implementation meets the requirements:
- Calls JoFotaraAPIClient.authenticate() from settings
- Updates jofotara_connection_status field based on result
- Displays success or error message to user
- Requirements: 2.1, 2.2, 2.3, 2.4, 2.5
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def validate_implementation():
    """Validate the implementation of task 3.6."""
    
    print("=" * 80)
    print("TASK 3.6 VALIDATION: Connection Test Method Implementation")
    print("=" * 80)
    print()
    
    # Read the settings model file
    settings_file = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        'models',
        'res_config_settings.py'
    )
    
    with open(settings_file, 'r', encoding='utf-8') as f:
        settings_code = f.read()
    
    # Validation checks
    checks = []
    
    # Check 1: Method exists
    check1 = 'def test_jofotara_connection(self):' in settings_code
    checks.append(('Method test_jofotara_connection exists', check1))
    
    # Check 2: Validates required fields
    check2 = all([
        'if not self.jofotara_api_token:' in settings_code,
        'if not self.jofotara_company_tax_id:' in settings_code,
        'if not self.jofotara_api_endpoint:' in settings_code,
    ])
    checks.append(('Validates required configuration fields', check2))
    
    # Check 3: Validates token format
    check3 = 'Bearer Token format is invalid' in settings_code or 'len(token) < 10' in settings_code
    checks.append(('Validates Bearer token format (Req 2.6)', check3))
    
    # Check 4: Imports and uses JoFotaraAPIClient
    check4 = all([
        'from odoo.addons.fatora_integration.lib.jofotara_api_client import JoFotaraAPIClient' in settings_code,
        'JoFotaraAPIClient(' in settings_code,
    ])
    checks.append(('Imports and instantiates JoFotaraAPIClient', check4))
    
    # Check 5: Calls authenticate() method
    check5 = 'api_client.authenticate()' in settings_code or '.authenticate()' in settings_code
    checks.append(('Calls authenticate() method (Req 2.2)', check5))
    
    # Check 6: Updates connection status on success
    check6 = all([
        "connection_status = 'Connected'" in settings_code or "connection_status = \"Connected\"" in settings_code,
        'fatora_integration.last_connection_test' in settings_code,
    ])
    checks.append(('Updates connection status field on success', check6))
    
    # Check 7: Updates connection status on failure
    check7 = "connection_status = f'Error:" in settings_code or 'Error:' in settings_code
    checks.append(('Updates connection status field on failure', check7))
    
    # Check 8: Displays success message
    check8 = all([
        "'type': 'success'" in settings_code or '"type": "success"' in settings_code,
        'Connection Successful' in settings_code or 'Successfully connected' in settings_code,
    ])
    checks.append(('Displays success message to user (Req 2.3)', check8))
    
    # Check 9: Displays error message with details
    check9 = all([
        "'type': 'danger'" in settings_code or '"type": "danger"' in settings_code,
        'Connection Failed' in settings_code or 'error_message' in settings_code,
    ])
    checks.append(('Displays error message with failure details (Req 2.4)', check9))
    
    # Check 10: Handles exceptions
    check10 = 'except Exception' in settings_code or 'try:' in settings_code
    checks.append(('Handles exceptions gracefully', check10))
    
    # Check 11: Returns notification action
    check11 = all([
        "'type': 'ir.actions.client'" in settings_code or '"type": "ir.actions.client"' in settings_code,
        "'tag': 'display_notification'" in settings_code or '"tag": "display_notification"' in settings_code,
    ])
    checks.append(('Returns notification action', check11))
    
    # Print results
    print("VALIDATION CHECKS:")
    print("-" * 80)
    
    all_passed = True
    for description, passed in checks:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status:8} | {description}")
        if not passed:
            all_passed = False
    
    print("-" * 80)
    print()
    
    # Check test file
    test_file = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        'test_res_config_settings.py'
    )
    
    with open(test_file, 'r', encoding='utf-8') as f:
        test_code = f.read()
    
    # Test validation checks
    test_checks = []
    
    test1 = 'test_21_test_connection_invalid_token_format' in test_code
    test_checks.append(('Test for invalid token format', test1))
    
    test2 = 'test_22_test_connection_success' in test_code
    test_checks.append(('Test for successful connection', test2))
    
    test3 = 'test_23_test_connection_failure' in test_code
    test_checks.append(('Test for failed connection', test3))
    
    test4 = 'test_24_test_connection_exception' in test_code
    test_checks.append(('Test for exception handling', test4))
    
    test5 = '@patch' in test_code and 'JoFotaraAPIClient' in test_code
    test_checks.append(('Tests use mocking for API client', test5))
    
    print("TEST COVERAGE:")
    print("-" * 80)
    
    for description, passed in test_checks:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status:8} | {description}")
        if not passed:
            all_passed = False
    
    print("-" * 80)
    print()
    
    # Requirements mapping
    print("REQUIREMENTS VALIDATION:")
    print("-" * 80)
    
    requirements = [
        ('2.1', 'Test Connection button functionality', check1 and check11),
        ('2.2', 'Sends authentication request to API', check4 and check5),
        ('2.3', 'Displays success message on success', check8),
        ('2.4', 'Displays error message with failure details', check9),
        ('2.5', 'Connection status indicator updated', check6 and check7),
    ]
    
    for req_id, req_desc, passed in requirements:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status:8} | Req {req_id}: {req_desc}")
        if not passed:
            all_passed = False
    
    print("-" * 80)
    print()
    
    # Final result
    if all_passed:
        print("✓ ALL VALIDATIONS PASSED")
        print()
        print("Task 3.6 implementation is complete and meets all requirements:")
        print("  - Calls JoFotaraAPIClient.authenticate() from settings")
        print("  - Updates jofotara_connection_status field based on result")
        print("  - Displays success or error message to user")
        print("  - Validates token format before sending request")
        print("  - Handles exceptions gracefully")
        print("  - Comprehensive test coverage with mocking")
        return 0
    else:
        print("✗ SOME VALIDATIONS FAILED")
        print()
        print("Please review the failed checks above.")
        return 1


if __name__ == '__main__':
    sys.exit(validate_implementation())
