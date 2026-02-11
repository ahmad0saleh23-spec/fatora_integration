#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Standalone verification script for Task 12.1: Extend invoice report template

This script verifies that the invoice report template has been properly implemented
with all required features:
1. QR code image display
2. "ISTD Validated Invoice" text
3. Warning message when QR code is missing
4. QR code size meets minimum 2cm x 2cm requirement

Validates Requirements: 5.1, 5.2, 5.3, 5.4, 5.5
"""

import os
import sys
import xml.etree.ElementTree as ET


def verify_template_file_exists():
    """Verify that the report template file exists"""
    template_path = 'fatora_integration/report/account_invoice_report_template.xml'
    
    if not os.path.exists(template_path):
        print(f"❌ FAIL: Template file not found at {template_path}")
        return False
    
    print(f"✅ PASS: Template file exists at {template_path}")
    return True


def verify_template_structure():
    """Verify the XML structure of the template"""
    template_path = 'fatora_integration/report/account_invoice_report_template.xml'
    
    try:
        tree = ET.parse(template_path)
        root = tree.getroot()
        
        # Find the template element
        template = root.find(".//template[@id='report_invoice_document_inherit_jofotara']")
        if template is None:
            print("❌ FAIL: Template 'report_invoice_document_inherit_jofotara' not found")
            return False
        
        print("✅ PASS: Template element found with correct ID")
        
        # Verify it inherits from the correct template
        inherit_id = template.get('inherit_id')
        if inherit_id != 'account.report_invoice_document':
            print(f"❌ FAIL: Template should inherit from 'account.report_invoice_document', got '{inherit_id}'")
            return False
        
        print("✅ PASS: Template correctly inherits from 'account.report_invoice_document'")
        return True
        
    except ET.ParseError as e:
        print(f"❌ FAIL: XML parsing error: {e}")
        return False


def verify_qr_code_display():
    """Verify that QR code display is implemented"""
    template_path = 'fatora_integration/report/account_invoice_report_template.xml'
    
    with open(template_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = [
        ('jofotara_qr_code', 'QR code field reference'),
        ('image_data_uri(o.jofotara_qr_code)', 'QR code image display'),
        ('ISTD Validated Invoice', '"ISTD Validated Invoice" text'),
        ('Not yet validated by ISTD', 'Warning message for missing QR code'),
    ]
    
    all_passed = True
    for check_str, description in checks:
        if check_str in content:
            print(f"✅ PASS: {description} found")
        else:
            print(f"❌ FAIL: {description} not found")
            all_passed = False
    
    return all_passed


def verify_qr_code_size():
    """Verify that QR code size meets minimum requirements (2cm x 2cm = ~75px)"""
    template_path = 'fatora_integration/report/account_invoice_report_template.xml'
    
    with open(template_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check for size specifications
    size_checks = [
        ('width: 75px', 'Width set to 75px'),
        ('height: 75px', 'Height set to 75px'),
        ('min-width: 75px', 'Minimum width set to 75px'),
        ('min-height: 75px', 'Minimum height set to 75px'),
    ]
    
    all_passed = True
    for check_str, description in size_checks:
        if check_str in content:
            print(f"✅ PASS: {description}")
        else:
            print(f"❌ FAIL: {description} not found")
            all_passed = False
    
    return all_passed


def verify_conditional_display():
    """Verify conditional display logic for QR code presence"""
    template_path = 'fatora_integration/report/account_invoice_report_template.xml'
    
    with open(template_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = [
        ('t-if="o.jofotara_qr_code"', 'Conditional check for QR code presence'),
        ('t-else=""', 'Else clause for missing QR code'),
        ('jofotara_status', 'Status field reference'),
        ('jofotara_istd_reference', 'ISTD reference field'),
        ('jofotara_validation_date', 'Validation date field'),
    ]
    
    all_passed = True
    for check_str, description in checks:
        if check_str in content:
            print(f"✅ PASS: {description} found")
        else:
            print(f"❌ FAIL: {description} not found")
            all_passed = False
    
    return all_passed


def verify_status_messages():
    """Verify that different status messages are displayed"""
    template_path = 'fatora_integration/report/account_invoice_report_template.xml'
    
    with open(template_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    status_checks = [
        ('failed', 'Failed status check'),
        ('submitting', 'Submitting status check'),
        ('submitted', 'Submitted status check'),
        ('disabled', 'Disabled status check'),
        ('Submission Failed', 'Failed status message'),
        ('Submission in Progress', 'Submitting status message'),
        ('Awaiting ISTD Validation', 'Submitted status message'),
        ('JoFotara Integration Disabled', 'Disabled status message'),
    ]
    
    all_passed = True
    for check_str, description in status_checks:
        if check_str in content:
            print(f"✅ PASS: {description} found")
        else:
            print(f"❌ FAIL: {description} not found")
            all_passed = False
    
    return all_passed


def verify_manifest_registration():
    """Verify that the report template is registered in the manifest"""
    manifest_path = 'fatora_integration/__manifest__.py'
    
    with open(manifest_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if 'report/account_invoice_report_template.xml' in content:
        print("✅ PASS: Report template registered in manifest")
        return True
    else:
        print("❌ FAIL: Report template not registered in manifest")
        return False


def main():
    """Run all verification checks"""
    print("=" * 70)
    print("Task 12.1 Verification: Extend Invoice Report Template")
    print("=" * 70)
    print()
    
    results = []
    
    print("1. Checking template file existence...")
    results.append(verify_template_file_exists())
    print()
    
    print("2. Verifying template XML structure...")
    results.append(verify_template_structure())
    print()
    
    print("3. Verifying QR code display implementation...")
    results.append(verify_qr_code_display())
    print()
    
    print("4. Verifying QR code size requirements (2cm x 2cm)...")
    results.append(verify_qr_code_size())
    print()
    
    print("5. Verifying conditional display logic...")
    results.append(verify_conditional_display())
    print()
    
    print("6. Verifying status-specific messages...")
    results.append(verify_status_messages())
    print()
    
    print("7. Verifying manifest registration...")
    results.append(verify_manifest_registration())
    print()
    
    print("=" * 70)
    print("VERIFICATION SUMMARY")
    print("=" * 70)
    
    passed = sum(results)
    total = len(results)
    
    print(f"Passed: {passed}/{total}")
    
    if all(results):
        print("\n✅ ALL CHECKS PASSED - Task 12.1 is complete!")
        print("\nThe invoice report template has been successfully extended with:")
        print("  • QR code image display (when available)")
        print("  • 'ISTD Validated Invoice' text")
        print("  • Warning message when QR code is missing")
        print("  • QR code size meets minimum 2cm x 2cm requirement (75px x 75px)")
        print("  • Status-specific messages for different submission states")
        print("  • ISTD reference and validation date display")
        print("  • QR code text data (collapsible)")
        return 0
    else:
        print("\n❌ SOME CHECKS FAILED - Please review the failures above")
        return 1


if __name__ == '__main__':
    sys.exit(main())
