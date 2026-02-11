#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Standalone test script for Validated Invoices Report (Task 13.4).

This script verifies that the validated invoices report is correctly implemented
without requiring a full Odoo environment.

Validates Requirements: 11.4
"""

import os
import sys
import xml.etree.ElementTree as ET


def test_report_xml_file_exists():
    """Test that the report XML file exists."""
    report_file = 'fatora_integration/report/jofotara_validated_invoices_report.xml'
    
    if not os.path.exists(report_file):
        print(f"❌ FAIL: Report file not found: {report_file}")
        return False
    
    print(f"✅ PASS: Report file exists: {report_file}")
    return True


def test_report_xml_is_valid():
    """Test that the report XML is valid."""
    report_file = 'fatora_integration/report/jofotara_validated_invoices_report.xml'
    
    try:
        tree = ET.parse(report_file)
        root = tree.getroot()
        print(f"✅ PASS: Report XML is valid")
        return True
    except ET.ParseError as e:
        print(f"❌ FAIL: Report XML is invalid: {e}")
        return False


def test_report_has_tree_view():
    """Test that the report has a tree view."""
    report_file = 'fatora_integration/report/jofotara_validated_invoices_report.xml'
    
    tree = ET.parse(report_file)
    root = tree.getroot()
    
    # Find tree view record
    tree_view = root.find(".//record[@id='view_jofotara_validated_invoices_tree']")
    
    if tree_view is None:
        print("❌ FAIL: Tree view not found")
        return False
    
    # Check model
    model_field = tree_view.find(".//field[@name='model']")
    if model_field is None or model_field.text != 'account.move':
        print("❌ FAIL: Tree view model is not account.move")
        return False
    
    print("✅ PASS: Tree view exists with correct model")
    return True


def test_report_tree_view_has_required_fields():
    """Test that the tree view has all required fields."""
    report_file = 'fatora_integration/report/jofotara_validated_invoices_report.xml'
    
    tree = ET.parse(report_file)
    root = tree.getroot()
    
    # Find tree view
    tree_view = root.find(".//record[@id='view_jofotara_validated_invoices_tree']")
    arch = tree_view.find(".//field[@name='arch']")
    
    # Convert arch to string for easier searching
    arch_str = ET.tostring(arch, encoding='unicode')
    
    required_fields = [
        'name',  # Invoice number
        'invoice_date',  # Invoice date
        'partner_id',  # Customer
        'jofotara_istd_reference',  # ISTD reference
        'jofotara_submission_date',  # Submission date
        'jofotara_validation_date',  # Validation date
        'amount_untaxed',  # Subtotal
        'amount_tax',  # Tax
        'amount_total',  # Total
    ]
    
    missing_fields = []
    for field in required_fields:
        if f'name="{field}"' not in arch_str:
            missing_fields.append(field)
    
    if missing_fields:
        print(f"❌ FAIL: Tree view missing required fields: {', '.join(missing_fields)}")
        return False
    
    print("✅ PASS: Tree view has all required fields")
    return True


def test_report_has_export_functionality():
    """Test that the tree view has export functionality enabled."""
    report_file = 'fatora_integration/report/jofotara_validated_invoices_report.xml'
    
    tree = ET.parse(report_file)
    root = tree.getroot()
    
    # Find tree view
    tree_view = root.find(".//record[@id='view_jofotara_validated_invoices_tree']")
    arch = tree_view.find(".//field[@name='arch']")
    
    # Convert arch to string
    arch_str = ET.tostring(arch, encoding='unicode')
    
    if 'export_xlsx="1"' not in arch_str:
        print("❌ FAIL: Tree view does not have export functionality enabled")
        return False
    
    print("✅ PASS: Tree view has export functionality enabled")
    return True


def test_report_has_search_view():
    """Test that the report has a search view."""
    report_file = 'fatora_integration/report/jofotara_validated_invoices_report.xml'
    
    tree = ET.parse(report_file)
    root = tree.getroot()
    
    # Find search view
    search_view = root.find(".//record[@id='view_jofotara_validated_invoices_search']")
    
    if search_view is None:
        print("❌ FAIL: Search view not found")
        return False
    
    print("✅ PASS: Search view exists")
    return True


def test_report_search_view_has_date_filters():
    """Test that the search view has date range filters."""
    report_file = 'fatora_integration/report/jofotara_validated_invoices_report.xml'
    
    tree = ET.parse(report_file)
    root = tree.getroot()
    
    # Find search view
    search_view = root.find(".//record[@id='view_jofotara_validated_invoices_search']")
    arch = search_view.find(".//field[@name='arch']")
    
    # Convert arch to string
    arch_str = ET.tostring(arch, encoding='unicode')
    
    required_filters = [
        'filter_invoice_date',
        'filter_submission_date',
        'filter_validation_date',
        'validated_today',
        'validated_this_week',
        'validated_this_month',
        'validated_this_year',
    ]
    
    missing_filters = []
    for filter_name in required_filters:
        if f'name="{filter_name}"' not in arch_str:
            missing_filters.append(filter_name)
    
    if missing_filters:
        print(f"❌ FAIL: Search view missing date filters: {', '.join(missing_filters)}")
        return False
    
    print("✅ PASS: Search view has all required date filters")
    return True


def test_report_has_pivot_view():
    """Test that the report has a pivot view for analytics."""
    report_file = 'fatora_integration/report/jofotara_validated_invoices_report.xml'
    
    tree = ET.parse(report_file)
    root = tree.getroot()
    
    # Find pivot view
    pivot_view = root.find(".//record[@id='view_jofotara_validated_invoices_pivot']")
    
    if pivot_view is None:
        print("❌ FAIL: Pivot view not found")
        return False
    
    print("✅ PASS: Pivot view exists")
    return True


def test_report_has_graph_view():
    """Test that the report has a graph view for analytics."""
    report_file = 'fatora_integration/report/jofotara_validated_invoices_report.xml'
    
    tree = ET.parse(report_file)
    root = tree.getroot()
    
    # Find graph view
    graph_view = root.find(".//record[@id='view_jofotara_validated_invoices_graph']")
    
    if graph_view is None:
        print("❌ FAIL: Graph view not found")
        return False
    
    print("✅ PASS: Graph view exists")
    return True


def test_report_action_exists():
    """Test that the report action exists."""
    report_file = 'fatora_integration/report/jofotara_validated_invoices_report.xml'
    
    tree = ET.parse(report_file)
    root = tree.getroot()
    
    # Find action
    action = root.find(".//record[@id='action_jofotara_validated_invoices_report']")
    
    if action is None:
        print("❌ FAIL: Report action not found")
        return False
    
    # Check model
    model_field = action.find(".//field[@name='res_model']")
    if model_field is None or model_field.text != 'account.move':
        print("❌ FAIL: Action model is not account.move")
        return False
    
    # Check view_mode includes required views
    view_mode_field = action.find(".//field[@name='view_mode']")
    if view_mode_field is None:
        print("❌ FAIL: Action view_mode not found")
        return False
    
    view_mode = view_mode_field.text
    required_views = ['tree', 'pivot', 'graph']
    missing_views = [v for v in required_views if v not in view_mode]
    
    if missing_views:
        print(f"❌ FAIL: Action missing views: {', '.join(missing_views)}")
        return False
    
    print("✅ PASS: Report action exists with correct configuration")
    return True


def test_report_action_has_correct_domain():
    """Test that the report action filters for validated invoices."""
    report_file = 'fatora_integration/report/jofotara_validated_invoices_report.xml'
    
    tree = ET.parse(report_file)
    root = tree.getroot()
    
    # Find action
    action = root.find(".//record[@id='action_jofotara_validated_invoices_report']")
    domain_field = action.find(".//field[@name='domain']")
    
    if domain_field is None:
        print("❌ FAIL: Action domain not found")
        return False
    
    domain = domain_field.text
    
    # Check for validated status filter
    if "jofotara_status" not in domain or "validated" not in domain:
        print("❌ FAIL: Action domain does not filter for validated status")
        return False
    
    # Check for customer invoice filter
    if "move_type" not in domain or "out_invoice" not in domain:
        print("❌ FAIL: Action domain does not filter for customer invoices")
        return False
    
    print("✅ PASS: Report action has correct domain")
    return True


def test_report_menu_item_exists():
    """Test that the report menu item exists."""
    report_file = 'fatora_integration/report/jofotara_validated_invoices_report.xml'
    
    tree = ET.parse(report_file)
    root = tree.getroot()
    
    # Find menu item
    menu = root.find(".//menuitem[@id='menu_jofotara_validated_invoices_report']")
    
    if menu is None:
        print("❌ FAIL: Report menu item not found")
        return False
    
    # Check menu attributes
    if menu.get('name') != 'Validated Invoices Report':
        print("❌ FAIL: Menu item has incorrect name")
        return False
    
    if menu.get('action') != 'action_jofotara_validated_invoices_report':
        print("❌ FAIL: Menu item has incorrect action")
        return False
    
    print("✅ PASS: Report menu item exists with correct configuration")
    return True


def test_manifest_includes_report():
    """Test that the manifest file includes the report XML."""
    manifest_file = 'fatora_integration/__manifest__.py'
    
    if not os.path.exists(manifest_file):
        print(f"❌ FAIL: Manifest file not found: {manifest_file}")
        return False
    
    with open(manifest_file, 'r', encoding='utf-8') as f:
        manifest_content = f.read()
    
    if 'jofotara_validated_invoices_report.xml' not in manifest_content:
        print("❌ FAIL: Manifest does not include report XML file")
        return False
    
    print("✅ PASS: Manifest includes report XML file")
    return True


def test_report_tree_view_has_totals():
    """Test that the tree view calculates totals."""
    report_file = 'fatora_integration/report/jofotara_validated_invoices_report.xml'
    
    tree = ET.parse(report_file)
    root = tree.getroot()
    
    # Find tree view
    tree_view = root.find(".//record[@id='view_jofotara_validated_invoices_tree']")
    arch = tree_view.find(".//field[@name='arch']")
    
    # Convert arch to string
    arch_str = ET.tostring(arch, encoding='unicode')
    
    # Check for sum attributes
    if 'sum="Total Subtotal"' not in arch_str:
        print("❌ FAIL: Tree view does not sum subtotals")
        return False
    
    if 'sum="Total Tax"' not in arch_str:
        print("❌ FAIL: Tree view does not sum taxes")
        return False
    
    if 'sum="Grand Total"' not in arch_str:
        print("❌ FAIL: Tree view does not sum totals")
        return False
    
    print("✅ PASS: Tree view calculates totals")
    return True


def main():
    """Run all tests."""
    print("=" * 70)
    print("VALIDATED INVOICES REPORT TEST SUITE (Task 13.4)")
    print("=" * 70)
    print()
    
    tests = [
        ("Report XML file exists", test_report_xml_file_exists),
        ("Report XML is valid", test_report_xml_is_valid),
        ("Report has tree view", test_report_has_tree_view),
        ("Tree view has required fields", test_report_tree_view_has_required_fields),
        ("Tree view has export functionality", test_report_has_export_functionality),
        ("Tree view calculates totals", test_report_tree_view_has_totals),
        ("Report has search view", test_report_has_search_view),
        ("Search view has date filters", test_report_search_view_has_date_filters),
        ("Report has pivot view", test_report_has_pivot_view),
        ("Report has graph view", test_report_has_graph_view),
        ("Report action exists", test_report_action_exists),
        ("Report action has correct domain", test_report_action_has_correct_domain),
        ("Report menu item exists", test_report_menu_item_exists),
        ("Manifest includes report", test_manifest_includes_report),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\nTest: {test_name}")
        print("-" * 70)
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ FAIL: Exception occurred: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"\nTotal Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Success Rate: {passed/total*100:.1f}%")
    
    if passed == total:
        print("\n✅ ALL TESTS PASSED!")
        return 0
    else:
        print("\n❌ SOME TESTS FAILED")
        print("\nFailed tests:")
        for test_name, result in results:
            if not result:
                print(f"  - {test_name}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
