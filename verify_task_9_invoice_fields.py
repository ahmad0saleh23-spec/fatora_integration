#!/usr/bin/env python3
"""
Verification script for Task 9: Checkpoint - Test invoice model extensions

This script verifies that all JoFotara fields are properly defined in the invoice model
and that the views are correctly configured.

Task 9 Requirements:
- All JoFotara fields exist on account.move model
- Fields are properly configured (readonly, indexed, etc.)
- Views display the fields correctly
- Retry button logic is implemented
"""

import os
import re
import sys


def check_model_fields():
    """Check that all required JoFotara fields are defined in the model"""
    print("=" * 80)
    print("CHECKING INVOICE MODEL FIELDS")
    print("=" * 80)
    
    model_file = "fatora_integration/models/account_move.py"
    
    if not os.path.exists(model_file):
        print(f"❌ ERROR: Model file not found: {model_file}")
        return False
    
    with open(model_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    required_fields = {
        'jofotara_status': 'Selection field for submission status',
        'jofotara_qr_code': 'Binary field for QR code image',
        'jofotara_qr_text': 'Text field for QR code text',
        'jofotara_submission_date': 'Datetime field for submission timestamp',
        'jofotara_validation_date': 'Datetime field for validation timestamp',
        'jofotara_error_message': 'Text field for error details',
        'jofotara_istd_reference': 'Char field for ISTD reference',
        'jofotara_can_retry': 'Boolean computed field for retry button'
    }
    
    all_found = True
    for field_name, description in required_fields.items():
        if f"{field_name} = fields." in content:
            print(f"✓ {field_name}: Found - {description}")
        else:
            print(f"❌ {field_name}: NOT FOUND - {description}")
            all_found = False
    
    return all_found


def check_field_properties():
    """Check that fields have correct properties (readonly, indexed, etc.)"""
    print("\n" + "=" * 80)
    print("CHECKING FIELD PROPERTIES")
    print("=" * 80)
    
    model_file = "fatora_integration/models/account_move.py"
    
    with open(model_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = {
        'jofotara_status has index=True': r'jofotara_status.*?index=True',
        'jofotara_istd_reference has index=True': r'jofotara_istd_reference.*?index=True',
        'jofotara_qr_code has attachment=True': r'jofotara_qr_code.*?attachment=True',
        'jofotara_status has readonly=True': r'jofotara_status.*?readonly=True',
        'jofotara_qr_code has readonly=True': r'jofotara_qr_code.*?readonly=True',
    }
    
    all_passed = True
    for check_name, pattern in checks.items():
        if re.search(pattern, content, re.DOTALL):
            print(f"✓ {check_name}")
        else:
            print(f"❌ {check_name}")
            all_passed = False
    
    return all_passed


def check_computed_field():
    """Check that _compute_jofotara_can_retry is implemented"""
    print("\n" + "=" * 80)
    print("CHECKING COMPUTED FIELD LOGIC")
    print("=" * 80)
    
    model_file = "fatora_integration/models/account_move.py"
    
    with open(model_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = {
        '_compute_jofotara_can_retry method exists': r'def _compute_jofotara_can_retry\(self\):',
        'Checks for failed status': r"jofotara_status == 'failed'",
        'Checks for posted state': r"state == 'posted'",
        '@api.depends decorator': r"@api\.depends\('jofotara_status'\)",
    }
    
    all_passed = True
    for check_name, pattern in checks.items():
        if re.search(pattern, content):
            print(f"✓ {check_name}")
        else:
            print(f"❌ {check_name}")
            all_passed = False
    
    return all_passed


def check_methods():
    """Check that required methods are implemented"""
    print("\n" + "=" * 80)
    print("CHECKING REQUIRED METHODS")
    print("=" * 80)
    
    model_file = "fatora_integration/models/account_move.py"
    
    with open(model_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    required_methods = {
        'action_post': 'Override to trigger JoFotara submission',
        'submit_to_jofotara': 'Submit invoice to JoFotara API',
        'retry_jofotara_submission': 'Retry failed submission',
        '_prepare_jofotara_payload': 'Format invoice data for API',
        '_store_jofotara_attachments': 'Store request/response as attachments',
        'write': 'Override to prevent modification of validated invoices',
    }
    
    all_found = True
    for method_name, description in required_methods.items():
        if f"def {method_name}(" in content:
            print(f"✓ {method_name}: Found - {description}")
        else:
            print(f"❌ {method_name}: NOT FOUND - {description}")
            all_found = False
    
    return all_found


def check_views():
    """Check that views are properly configured"""
    print("\n" + "=" * 80)
    print("CHECKING VIEW CONFIGURATION")
    print("=" * 80)
    
    view_file = "fatora_integration/views/account_move_views.xml"
    
    if not os.path.exists(view_file):
        print(f"❌ ERROR: View file not found: {view_file}")
        return False
    
    with open(view_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = {
        'Form view extension exists': r'view_move_form_jofotara',
        'Status bar in header': r'<field name="jofotara_status" widget="statusbar"',
        'Retry button exists': r'<button name="retry_jofotara_submission"',
        'JoFotara tab exists': r'<page string="JoFotara E-Invoicing"',
        'QR code field displayed': r'<field name="jofotara_qr_code"',
        'Error message field displayed': r'<field name="jofotara_error_message"',
        'List view extension exists': r'view_invoice_tree_jofotara',
        'Status column in list': r'<field name="jofotara_status"',
        'Search filters exist': r'view_account_invoice_filter_jofotara',
        'Batch submit action exists': r'action_invoice_batch_submit_jofotara',
    }
    
    all_passed = True
    for check_name, pattern in checks.items():
        if re.search(pattern, content):
            print(f"✓ {check_name}")
        else:
            print(f"❌ {check_name}")
            all_passed = False
    
    return all_passed


def check_write_protection():
    """Check that write protection for validated invoices is implemented"""
    print("\n" + "=" * 80)
    print("CHECKING WRITE PROTECTION LOGIC")
    print("=" * 80)
    
    model_file = "fatora_integration/models/account_move.py"
    
    with open(model_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = {
        'write method override exists': r'def write\(self, vals\):',
        'Checks for validated status': r"jofotara_status == 'validated'",
        'Raises UserError': r'raise UserError',
        'Allows JoFotara fields': r'allowed_fields',
        'Calls parent write': r'super\(.*?\)\.write\(vals\)',
    }
    
    all_passed = True
    for check_name, pattern in checks.items():
        if re.search(pattern, content):
            print(f"✓ {check_name}")
        else:
            print(f"❌ {check_name}")
            all_passed = False
    
    return all_passed


def check_attachment_storage():
    """Check that attachment storage is implemented"""
    print("\n" + "=" * 80)
    print("CHECKING ATTACHMENT STORAGE")
    print("=" * 80)
    
    model_file = "fatora_integration/models/account_move.py"
    
    with open(model_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    checks = {
        '_store_jofotara_attachments method exists': r'def _store_jofotara_attachments\(self, payload, response\):',
        'Creates request attachment': r"'jofotara_request_",
        'Creates response attachment': r"'jofotara_response_",
        'Creates QR code attachment': r"'jofotara_qr_code_",
        'Uses timestamp in filename': r'timestamp.*strftime',
        'Links to invoice': r"'res_model': 'account.move'",
    }
    
    all_passed = True
    for check_name, pattern in checks.items():
        if re.search(pattern, content):
            print(f"✓ {check_name}")
        else:
            print(f"❌ {check_name}")
            all_passed = False
    
    return all_passed


def main():
    """Run all verification checks"""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 15 + "TASK 9: INVOICE MODEL EXTENSIONS VERIFICATION" + " " * 16 + "║")
    print("╚" + "=" * 78 + "╝")
    print("\n")
    
    results = []
    
    # Run all checks
    results.append(("Model Fields", check_model_fields()))
    results.append(("Field Properties", check_field_properties()))
    results.append(("Computed Field Logic", check_computed_field()))
    results.append(("Required Methods", check_methods()))
    results.append(("View Configuration", check_views()))
    results.append(("Write Protection", check_write_protection()))
    results.append(("Attachment Storage", check_attachment_storage()))
    
    # Print summary
    print("\n" + "=" * 80)
    print("VERIFICATION SUMMARY")
    print("=" * 80)
    
    all_passed = True
    for check_name, passed in results:
        status = "✓ PASS" if passed else "❌ FAIL"
        print(f"{status}: {check_name}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 80)
    if all_passed:
        print("✓ ALL CHECKS PASSED - Invoice model extensions are properly implemented!")
        print("=" * 80)
        return 0
    else:
        print("❌ SOME CHECKS FAILED - Please review the implementation")
        print("=" * 80)
        return 1


if __name__ == "__main__":
    sys.exit(main())
