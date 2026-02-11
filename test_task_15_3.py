#!/usr/bin/env python3
"""
Test script for Task 15.3: Add batch action to invoice list view

This script verifies that:
1. Server action exists and is properly configured
2. Server action launches the batch submission wizard
3. Batch size limit of 100 invoices is enforced in the server action
4. Server action passes selected invoices to the wizard

Validates Requirements: 12.1, 12.6
"""

import sys
import os
import re

# Add the module path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_batch_action_launches_wizard():
    """Test that the batch action launches the wizard correctly"""
    
    print("=" * 80)
    print("Testing Task 15.3: Add batch action to invoice list view")
    print("=" * 80)
    
    # Test 1: Check that the server action exists
    print("\n1. Checking server action configuration...")
    
    view_file = "fatora_integration/views/account_move_views.xml"
    
    if not os.path.exists(view_file):
        print(f"❌ FAILED: View file {view_file} not found")
        return False
    
    with open(view_file, 'r', encoding='utf-8') as f:
        view_content = f.read()
    
    # Check for server action
    if 'action_invoice_batch_submit_jofotara' not in view_content:
        print("❌ FAILED: Server action not found")
        return False
    
    print("✅ PASSED: Server action exists")
    
    # Test 2: Check that server action launches wizard
    print("\n2. Checking that server action launches wizard...")
    
    # Extract the server action code
    server_action_pattern = r'<record id="action_invoice_batch_submit_jofotara".*?</record>'
    server_action_match = re.search(server_action_pattern, view_content, re.DOTALL)
    
    if not server_action_match:
        print("❌ FAILED: Could not extract server action code")
        return False
    
    server_action_code = server_action_match.group(0)
    
    # Check that it launches the wizard
    wizard_indicators = [
        'jofotara.batch.submit',  # Wizard model name
        'ir.actions.act_window',  # Action type
        'target',                  # Target parameter
        'new',                     # New window target
    ]
    
    all_indicators_present = all(indicator in server_action_code for indicator in wizard_indicators)
    
    if all_indicators_present:
        print("✅ PASSED: Server action launches batch submission wizard")
    else:
        print("❌ FAILED: Server action does not properly launch wizard")
        missing = [ind for ind in wizard_indicators if ind not in server_action_code]
        print(f"   Missing indicators: {missing}")
        return False
    
    # Test 3: Check batch size limit enforcement
    print("\n3. Checking batch size limit enforcement...")
    
    if 'len(records) > 100' in server_action_code or 'len(records) &gt; 100' in server_action_code:
        print("✅ PASSED: Batch size limit of 100 invoices is enforced in server action")
    else:
        print("❌ FAILED: Batch size limit not enforced in server action")
        return False
    
    # Test 4: Check that selected invoices are passed to wizard
    print("\n4. Checking that selected invoices are passed to wizard...")
    
    context_indicators = [
        'default_invoice_ids',  # Pass invoice IDs to wizard
        'records.ids',          # Use selected record IDs
        'default_total_count',  # Pass total count
    ]
    
    all_context_present = all(indicator in server_action_code for indicator in context_indicators)
    
    if all_context_present:
        print("✅ PASSED: Server action passes selected invoices to wizard")
    else:
        print("❌ FAILED: Server action does not properly pass invoice selection to wizard")
        missing = [ind for ind in context_indicators if ind not in server_action_code]
        print(f"   Missing context parameters: {missing}")
        return False
    
    # Test 5: Check error notification for exceeding limit
    print("\n5. Checking error notification for batch size limit...")
    
    error_indicators = [
        'Batch Size Limit Exceeded',
        'display_notification',
        'danger',
    ]
    
    all_error_present = all(indicator in server_action_code for indicator in error_indicators)
    
    if all_error_present:
        print("✅ PASSED: Server action displays error notification when limit exceeded")
    else:
        print("❌ FAILED: Error notification not properly configured")
        return False
    
    # Test 6: Verify wizard exists
    print("\n6. Verifying batch submission wizard exists...")
    
    wizard_file = "fatora_integration/wizards/jofotara_batch_submit.py"
    wizard_view_file = "fatora_integration/wizards/jofotara_batch_submit_views.xml"
    
    if not os.path.exists(wizard_file):
        print(f"❌ FAILED: Wizard model file {wizard_file} not found")
        return False
    
    if not os.path.exists(wizard_view_file):
        print(f"❌ FAILED: Wizard view file {wizard_view_file} not found")
        return False
    
    print("✅ PASSED: Batch submission wizard files exist")
    
    # Test 7: Verify wizard has required functionality
    print("\n7. Verifying wizard functionality...")
    
    with open(wizard_file, 'r', encoding='utf-8') as f:
        wizard_content = f.read()
    
    wizard_features = [
        'class JoFotaraBatchSubmit',
        'def submit_batch(self):',
        'progress_percentage',
        'success_count',
        'failed_count',
        'error_log',
        'summary_message',
    ]
    
    all_features_present = all(feature in wizard_content for feature in wizard_features)
    
    if all_features_present:
        print("✅ PASSED: Wizard has all required features (progress tracking, error logging, summary)")
    else:
        print("❌ FAILED: Wizard is missing some required features")
        missing = [f for f in wizard_features if f not in wizard_content]
        print(f"   Missing features: {missing}")
        return False
    
    print("\n" + "=" * 80)
    print("✅ ALL TESTS PASSED - Task 15.3 is complete!")
    print("=" * 80)
    print("\nImplemented features:")
    print("  • Server action 'Submit to JoFotara' in invoice list view")
    print("  • Launches batch submission wizard with progress tracking")
    print("  • Enforces 100-invoice batch size limit")
    print("  • Passes selected invoices to wizard via context")
    print("  • Displays error notification when limit exceeded")
    print("  • Wizard provides detailed progress tracking and error logging")
    print("\nValidates Requirements: 12.1, 12.6")
    print("\nUser Experience:")
    print("  1. User selects invoices in list view")
    print("  2. User clicks 'Submit to JoFotara' action")
    print("  3. If > 100 invoices: Error notification displayed")
    print("  4. If ≤ 100 invoices: Wizard opens with selected invoices")
    print("  5. User clicks 'Start Submission' in wizard")
    print("  6. Wizard shows real-time progress and results")
    print("  7. User reviews summary and error log (if any)")
    
    return True


if __name__ == '__main__':
    try:
        success = test_batch_action_launches_wizard()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
