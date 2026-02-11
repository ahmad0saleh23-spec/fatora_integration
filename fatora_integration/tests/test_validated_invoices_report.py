# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Unit tests for the Validated Invoices Report.

This test module verifies that the validated invoices report correctly:
1. Shows only validated invoices
2. Filters by date range
3. Includes submission and validation dates
4. Supports export functionality
5. Provides analytics views (pivot, graph)

Validates Requirements: 11.4
"""

from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from datetime import datetime, timedelta
from odoo import fields


@tagged('post_install', '-at_install', 'jofotara_report')
class TestValidatedInvoicesReport(TransactionCase):
    """Test suite for the Validated Invoices Report."""
    
    def setUp(self):
        """Set up test data for validated invoices report tests."""
        super(TestValidatedInvoicesReport, self).setUp()
        
        # Create test partner
        self.partner = self.env['res.partner'].create({
            'name': 'Test Customer',
            'vat': '1234567890',
            'is_company': True,
        })
        
        # Create test product
        self.product = self.env['product.product'].create({
            'name': 'Test Product',
            'type': 'service',
            'list_price': 100.0,
        })
        
        # Create test invoices with different statuses
        self.validated_invoice_1 = self._create_test_invoice(
            'INV/2025/0001',
            datetime.now() - timedelta(days=10),
            'validated'
        )
        
        self.validated_invoice_2 = self._create_test_invoice(
            'INV/2025/0002',
            datetime.now() - timedelta(days=5),
            'validated'
        )
        
        self.validated_invoice_3 = self._create_test_invoice(
            'INV/2025/0003',
            datetime.now() - timedelta(days=1),
            'validated'
        )
        
        # Create non-validated invoices (should not appear in report)
        self.not_submitted_invoice = self._create_test_invoice(
            'INV/2025/0004',
            datetime.now(),
            'not_submitted'
        )
        
        self.failed_invoice = self._create_test_invoice(
            'INV/2025/0005',
            datetime.now(),
            'failed'
        )
    
    def _create_test_invoice(self, name, invoice_date, jofotara_status):
        """
        Helper method to create a test invoice with JoFotara fields.
        
        Args:
            name (str): Invoice number
            invoice_date (datetime): Invoice date
            jofotara_status (str): JoFotara status
            
        Returns:
            account.move: Created invoice record
        """
        invoice = self.env['account.move'].create({
            'name': name,
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_date': invoice_date,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'quantity': 1,
                'price_unit': 100.0,
            })],
        })
        
        # Update JoFotara fields
        jofotara_vals = {
            'jofotara_status': jofotara_status,
        }
        
        if jofotara_status == 'validated':
            jofotara_vals.update({
                'jofotara_submission_date': invoice_date,
                'jofotara_validation_date': invoice_date + timedelta(hours=1),
                'jofotara_istd_reference': f'ISTD-{name}',
                'jofotara_qr_code': b'fake_qr_code_data',
                'jofotara_qr_text': f'ISTD|1234567890|{name}|{invoice_date.date()}|100.00|16.00',
            })
        
        invoice.write(jofotara_vals)
        
        return invoice
    
    def test_report_action_exists(self):
        """Test that the validated invoices report action exists."""
        action = self.env.ref('fatora_integration.action_jofotara_validated_invoices_report')
        
        self.assertTrue(action, "Report action should exist")
        self.assertEqual(action.res_model, 'account.move', "Report should be based on account.move model")
        self.assertIn('tree', action.view_mode, "Report should have tree view")
        self.assertIn('pivot', action.view_mode, "Report should have pivot view")
        self.assertIn('graph', action.view_mode, "Report should have graph view")
    
    def test_report_domain_filters_validated_only(self):
        """Test that the report domain filters only validated invoices."""
        action = self.env.ref('fatora_integration.action_jofotara_validated_invoices_report')
        
        # Check domain
        self.assertIn(('jofotara_status', '=', 'validated'), action.domain,
                     "Report domain should filter for validated status")
        self.assertIn(('move_type', 'in', ['out_invoice', 'out_refund']), action.domain,
                     "Report domain should filter for customer invoices")
    
    def test_report_shows_only_validated_invoices(self):
        """Test that the report shows only validated invoices."""
        # Get the report action domain
        action = self.env.ref('fatora_integration.action_jofotara_validated_invoices_report')
        domain = action.domain
        
        # Search for invoices using the report domain
        validated_invoices = self.env['account.move'].search(domain)
        
        # Verify only validated invoices are returned
        self.assertEqual(len(validated_invoices), 3,
                        "Report should show exactly 3 validated invoices")
        
        self.assertIn(self.validated_invoice_1, validated_invoices,
                     "Validated invoice 1 should be in report")
        self.assertIn(self.validated_invoice_2, validated_invoices,
                     "Validated invoice 2 should be in report")
        self.assertIn(self.validated_invoice_3, validated_invoices,
                     "Validated invoice 3 should be in report")
        
        self.assertNotIn(self.not_submitted_invoice, validated_invoices,
                        "Not submitted invoice should not be in report")
        self.assertNotIn(self.failed_invoice, validated_invoices,
                        "Failed invoice should not be in report")
    
    def test_report_tree_view_has_required_fields(self):
        """Test that the report tree view includes all required fields."""
        tree_view = self.env.ref('fatora_integration.view_jofotara_validated_invoices_tree')
        
        # Parse the view architecture
        arch = tree_view.arch
        
        # Check for required fields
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
        
        for field in required_fields:
            self.assertIn(field, arch,
                         f"Tree view should include field '{field}'")
    
    def test_report_search_view_has_date_filters(self):
        """Test that the report search view includes date range filters."""
        search_view = self.env.ref('fatora_integration.view_jofotara_validated_invoices_search')
        
        # Parse the view architecture
        arch = search_view.arch
        
        # Check for date filters
        self.assertIn('filter_invoice_date', arch,
                     "Search view should have invoice date filter")
        self.assertIn('filter_submission_date', arch,
                     "Search view should have submission date filter")
        self.assertIn('filter_validation_date', arch,
                     "Search view should have validation date filter")
        
        # Check for quick date filters
        self.assertIn('validated_today', arch,
                     "Search view should have 'validated today' filter")
        self.assertIn('validated_this_week', arch,
                     "Search view should have 'validated this week' filter")
        self.assertIn('validated_this_month', arch,
                     "Search view should have 'validated this month' filter")
        self.assertIn('validated_this_year', arch,
                     "Search view should have 'validated this year' filter")
    
    def test_report_date_range_filtering(self):
        """Test that date range filtering works correctly."""
        # Test filtering by validation date
        recent_date = datetime.now() - timedelta(days=2)
        
        domain = [
            ('jofotara_status', '=', 'validated'),
            ('move_type', 'in', ['out_invoice', 'out_refund']),
            ('jofotara_validation_date', '>=', recent_date)
        ]
        
        recent_invoices = self.env['account.move'].search(domain)
        
        # Should only include invoices validated in the last 2 days
        self.assertIn(self.validated_invoice_3, recent_invoices,
                     "Recently validated invoice should be in filtered results")
        self.assertNotIn(self.validated_invoice_1, recent_invoices,
                        "Old validated invoice should not be in filtered results")
    
    def test_report_includes_submission_and_validation_dates(self):
        """Test that the report includes submission and validation dates."""
        # Get a validated invoice
        invoice = self.validated_invoice_1
        
        # Verify dates are set
        self.assertTrue(invoice.jofotara_submission_date,
                       "Validated invoice should have submission date")
        self.assertTrue(invoice.jofotara_validation_date,
                       "Validated invoice should have validation date")
        
        # Verify dates are accessible in the report
        tree_view = self.env.ref('fatora_integration.view_jofotara_validated_invoices_tree')
        arch = tree_view.arch
        
        self.assertIn('jofotara_submission_date', arch,
                     "Tree view should display submission date")
        self.assertIn('jofotara_validation_date', arch,
                     "Tree view should display validation date")
    
    def test_report_export_functionality(self):
        """Test that the report supports export functionality."""
        tree_view = self.env.ref('fatora_integration.view_jofotara_validated_invoices_tree')
        
        # Check that export is enabled
        arch = tree_view.arch
        self.assertIn('export_xlsx="1"', arch,
                     "Tree view should have export functionality enabled")
    
    def test_report_pivot_view_exists(self):
        """Test that the report has a pivot view for analytics."""
        pivot_view = self.env.ref('fatora_integration.view_jofotara_validated_invoices_pivot')
        
        self.assertTrue(pivot_view, "Pivot view should exist")
        self.assertEqual(pivot_view.model, 'account.move',
                        "Pivot view should be for account.move model")
        
        # Check that pivot view includes key fields
        arch = pivot_view.arch
        self.assertIn('partner_id', arch, "Pivot view should include customer field")
        self.assertIn('jofotara_validation_date', arch,
                     "Pivot view should include validation date")
        self.assertIn('amount_total', arch, "Pivot view should include total amount")
    
    def test_report_graph_view_exists(self):
        """Test that the report has a graph view for analytics."""
        graph_view = self.env.ref('fatora_integration.view_jofotara_validated_invoices_graph')
        
        self.assertTrue(graph_view, "Graph view should exist")
        self.assertEqual(graph_view.model, 'account.move',
                        "Graph view should be for account.move model")
        
        # Check that graph view includes key fields
        arch = graph_view.arch
        self.assertIn('jofotara_validation_date', arch,
                     "Graph view should include validation date")
        self.assertIn('amount_total', arch, "Graph view should include total amount")
    
    def test_report_menu_item_exists(self):
        """Test that the report menu item exists."""
        menu = self.env.ref('fatora_integration.menu_jofotara_validated_invoices_report')
        
        self.assertTrue(menu, "Report menu item should exist")
        self.assertEqual(menu.name, 'Validated Invoices Report',
                        "Menu item should have correct name")
        self.assertEqual(menu.action.id,
                        self.env.ref('fatora_integration.action_jofotara_validated_invoices_report').id,
                        "Menu item should link to correct action")
    
    def test_report_context_defaults(self):
        """Test that the report has appropriate default context."""
        action = self.env.ref('fatora_integration.action_jofotara_validated_invoices_report')
        
        # Check context
        context = action.context
        self.assertIn('search_default_validated_this_month', context,
                     "Report should default to showing this month's validated invoices")
        self.assertFalse(context.get('create', True),
                        "Report should disable create")
        self.assertFalse(context.get('edit', True),
                        "Report should disable edit")
        self.assertFalse(context.get('delete', True),
                        "Report should disable delete")
    
    def test_report_totals_calculation(self):
        """Test that the report correctly calculates totals."""
        # Get all validated invoices
        domain = [
            ('jofotara_status', '=', 'validated'),
            ('move_type', 'in', ['out_invoice', 'out_refund'])
        ]
        validated_invoices = self.env['account.move'].search(domain)
        
        # Calculate expected totals
        expected_total = sum(inv.amount_total for inv in validated_invoices)
        expected_tax = sum(inv.amount_tax for inv in validated_invoices)
        expected_subtotal = sum(inv.amount_untaxed for inv in validated_invoices)
        
        # Verify totals are non-zero
        self.assertGreater(expected_total, 0, "Total should be greater than 0")
        self.assertGreater(expected_subtotal, 0, "Subtotal should be greater than 0")
        
        # Verify the tree view has sum attributes for totals
        tree_view = self.env.ref('fatora_integration.view_jofotara_validated_invoices_tree')
        arch = tree_view.arch
        
        self.assertIn('sum="Total Subtotal"', arch,
                     "Tree view should sum subtotals")
        self.assertIn('sum="Total Tax"', arch,
                     "Tree view should sum taxes")
        self.assertIn('sum="Grand Total"', arch,
                     "Tree view should sum totals")
    
    def test_report_help_message(self):
        """Test that the report has a helpful empty state message."""
        action = self.env.ref('fatora_integration.action_jofotara_validated_invoices_report')
        
        # Check help text exists
        self.assertTrue(action.help, "Report should have help text")
        self.assertIn('validated', action.help.lower(),
                     "Help text should mention validated invoices")
        self.assertIn('export', action.help.lower(),
                     "Help text should mention export functionality")
