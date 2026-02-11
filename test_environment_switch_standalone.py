#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Standalone test script for environment switch wizard.

This script tests the environment switch wizard functionality without
requiring a full Odoo installation.
"""

import sys
import os

# Add the module to the path
sys.path.insert(0, os.path.dirname(__file__))


def test_wizard_model_structure():
    """Test that the wizard model has the correct structure."""
    print("Testing wizard model structure...")
    
    # Read the wizard model file
    with open('fatora_integration/wizards/jofotara_environment_switch.py', 'r') as f:
        content = f.read()
    
    # Check for required elements
    checks = {
        'Model name': '_name = \'jofotara.environment.switch\'',
        'Current environment field': 'current_environment = fields.Selection',
        'Target environment field': 'target_environment = fields.Selection',
        'Warning message field': 'warning_message = fields.Html',
        'Confirm action': 'def action_confirm_switch',
        'Cancel action': 'def action_cancel',
        'Warning computation': 'def _compute_warning_message',
        'Production warning': 'PRODUCTION environment',
        'Test warning': 'TEST environment',
    }
    
    passed = 0
    failed = 0
    
    for check_name, check_string in checks.items():
        if check_string in content:
            print(f"  ✓ {check_name}")
            passed += 1
        else:
            print(f"  ✗ {check_name} - NOT FOUND")
            failed += 1
    
    print(f"\nModel structure: {passed} passed, {failed} failed")
    return failed == 0


def test_wizard_view_structure():
    """Test that the wizard view has the correct structure."""
    print("\nTesting wizard view structure...")
    
    # Read the wizard view file
    with open('fatora_integration/wizards/jofotara_environment_switch_views.xml', 'r') as f:
        content = f.read()
    
    # Check for required elements
    checks = {
        'Form view': '<form string="Confirm Environment Switch">',
        'Current environment field': 'field name="current_environment"',
        'Target environment field': 'field name="target_environment"',
        'Warning message field': 'field name="warning_message"',
        'Confirm button': 'name="action_confirm_switch"',
        'Cancel button': 'name="action_cancel"',
        'Action definition': 'id="action_jofotara_environment_switch"',
        'Target new': 'target">new',
    }
    
    passed = 0
    failed = 0
    
    for check_name, check_string in checks.items():
        if check_string in content:
            print(f"  ✓ {check_name}")
            passed += 1
        else:
            print(f"  ✗ {check_name} - NOT FOUND")
            failed += 1
    
    print(f"\nView structure: {passed} passed, {failed} failed")
    return failed == 0


def test_manifest_updated():
    """Test that the manifest includes the new wizard view."""
    print("\nTesting manifest update...")
    
    # Read the manifest file
    with open('fatora_integration/__manifest__.py', 'r') as f:
        content = f.read()
    
    # Check for wizard view
    if 'jofotara_environment_switch_views.xml' in content:
        print("  ✓ Wizard view added to manifest")
        return True
    else:
        print("  ✗ Wizard view NOT in manifest")
        return False


def test_security_updated():
    """Test that security rules include the wizard."""
    print("\nTesting security update...")
    
    # Read the security file
    with open('fatora_integration/security/ir.model.access.csv', 'r') as f:
        content = f.read()
    
    # Check for wizard access
    if 'jofotara.environment.switch' in content:
        print("  ✓ Wizard access rules added")
        return True
    else:
        print("  ✗ Wizard access rules NOT found")
        return False


def test_wizards_init_updated():
    """Test that wizards __init__.py imports the new wizard."""
    print("\nTesting wizards __init__.py update...")
    
    # Read the wizards init file
    with open('fatora_integration/wizards/__init__.py', 'r') as f:
        content = f.read()
    
    # Check for import
    if 'jofotara_environment_switch' in content:
        print("  ✓ Wizard imported in __init__.py")
        return True
    else:
        print("  ✗ Wizard NOT imported in __init__.py")
        return False


def test_settings_model_updated():
    """Test that settings model has environment switch trigger."""
    print("\nTesting settings model update...")
    
    # Read the settings model file
    with open('fatora_integration/models/res_config_settings.py', 'r') as f:
        content = f.read()
    
    checks = {
        'Trigger wizard method': 'def _trigger_environment_switch_wizard',
        'Execute override': 'def execute(self):',
        'Environment check': 'old_environment',
    }
    
    passed = 0
    failed = 0
    
    for check_name, check_string in checks.items():
        if check_string in content:
            print(f"  ✓ {check_name}")
            passed += 1
        else:
            print(f"  ✗ {check_name} - NOT FOUND")
            failed += 1
    
    print(f"\nSettings model: {passed} passed, {failed} failed")
    return failed == 0


def test_unit_tests_created():
    """Test that unit tests were created."""
    print("\nTesting unit tests creation...")
    
    # Check if test file exists
    if not os.path.exists('fatora_integration/tests/test_environment_switch_wizard.py'):
        print("  ✗ Test file NOT found")
        return False
    
    # Read the test file
    with open('fatora_integration/tests/test_environment_switch_wizard.py', 'r') as f:
        content = f.read()
    
    # Check for test methods
    checks = {
        'Test class': 'class TestEnvironmentSwitchWizard',
        'Test wizard creation': 'def test_wizard_creation',
        'Test production warning': 'def test_warning_message_for_production',
        'Test confirm switch': 'def test_confirm_switch_updates_environment',
        'Test cancel': 'def test_cancel_does_not_update_environment',
        'Tagged': '@tagged',
    }
    
    passed = 0
    failed = 0
    
    for check_name, check_string in checks.items():
        if check_string in content:
            print(f"  ✓ {check_name}")
            passed += 1
        else:
            print(f"  ✗ {check_name} - NOT FOUND")
            failed += 1
    
    print(f"\nUnit tests: {passed} passed, {failed} failed")
    return failed == 0


def main():
    """Run all tests."""
    print("=" * 70)
    print("Environment Switch Wizard - Standalone Test Suite")
    print("=" * 70)
    
    results = []
    
    # Run all tests
    results.append(("Wizard Model Structure", test_wizard_model_structure()))
    results.append(("Wizard View Structure", test_wizard_view_structure()))
    results.append(("Manifest Updated", test_manifest_updated()))
    results.append(("Security Updated", test_security_updated()))
    results.append(("Wizards Init Updated", test_wizards_init_updated()))
    results.append(("Settings Model Updated", test_settings_model_updated()))
    results.append(("Unit Tests Created", test_unit_tests_created()))
    
    # Summary
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    failed = sum(1 for _, result in results if not result)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("\n🎉 All tests passed!")
        return 0
    else:
        print(f"\n❌ {failed} test(s) failed")
        return 1


if __name__ == '__main__':
    sys.exit(main())
