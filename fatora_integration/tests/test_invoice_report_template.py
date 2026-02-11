# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Unit tests for invoice report template with QR code functionality.

Tests verify that the invoice report template correctly displays:
- QR code image when available
- "ISTD Validated Invoice" text
- Warning message when QR code is missing
- QR code size meets minimum requirements

Validates Requirements: 5.1, 5.2, 5.3, 5.4, 5.5
Validates Task: 12.1 Extend invoice report template
"""

from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from odoo import fields
import base64


@tagged('post_install', '-at_install', 'jofotara_report')
class TestInvoiceReportTemplate(TransactionCase):
    """Test invoice report template QR code functionality"""
    
    def setUp(self):
        super().setUp()
        
        # Create a test partner
        self.partner = self.env['res.partner'].create({
            'name': 'Test Customer',
            'email': 'test@example.com',
        })
        
        # Create a test product
        self.product = self.env['res.product'].create({
            'name': 'Test Product',
            'list_price': 100.0,
        })
        
        # Create a test invoice
        self.invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_date': fields.Date.today(),
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'quantity': 1,
                'price_unit': 100.0,
            })],
        })
        
        # Create a simple test QR code image (1x1 pixel PNG)
        # This is a minimal valid PNG file in base64
        self.test_qr_code = base64.b64encode(
            b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
            b'\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\x00\x01'
            b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
        )
    
    def test_report_template_exists(self):
        """Test that the report template is properly registered"""
        template = self.env.ref(
            'fatora_integration.report_invoice_document_inherit_jofotara',
            raise_if_not_found=False
        )
        self.assertIsNotNone(
            template,
            "Invoice report template should be registered"
        )
    
    def test_invoice_with_qr_code_fields(self):
        """Test that invoice has all required QR code fields"""
        # Verify all required fields exist
        self.assertTrue(
            hasattr(self.invoice, 'jofotara_qr_code'),
            "Invoice should have jofotara_qr_code field"
        )
        self.assertTrue(
            hasattr(self.invoice, 'jofotara_qr_text'),
            "Invoice should have jofotara_qr_text field"
        )
        self.assertTrue(
            hasattr(self.invoice, 'jofotara_status'),
            "Invoice should have jofotara_status field"
        )
        self.assertTrue(
            hasattr(self.invoice, 'jofotara_istd_reference'),
            "Invoice should have jofotara_istd_reference field"
        )
        self.assertTrue(
            hasattr(self.invoice, 'jofotara_validation_date'),
            "Invoice should have jofotara_validation_date field"
        )
    
    def test_invoice_without_qr_code(self):
        """Test invoice without QR code shows warning message"""
        # Invoice should not have QR code initially
        self.assertFalse(
            self.invoice.jofotara_qr_code,
            "New invoice should not have QR code"
        )
        
        # Status should be 'not_submitted'
        self.assertEqual(
            self.invoice.jofotara_status,
            'not_submitted',
            "New invoice status should be 'not_submitted'"
        )
        
        # Render the report to verify it doesn't crash
        report = self.env.ref('account.account_invoices')
        html, _ = report._render_qweb_html(self.invoice.ids)
        
        # Verify the HTML contains the warning message
        self.assertIn(
            'Not yet validated by ISTD',
            html.decode('utf-8'),
            "Report should contain warning message when QR code is missing"
        )
    
    def test_invoice_with_qr_code(self):
        """Test invoice with QR code displays correctly"""
        # Add QR code to invoice
        self.invoice.write({
            'jofotara_qr_code': self.test_qr_code,
            'jofotara_qr_text': 'ISTD|1234567890|INV/2025/0001|2025-01-15|1160.00|160.00',
            'jofotara_status': 'validated',
            'jofotara_istd_reference': 'ISTD-2025-123456',
            'jofotara_validation_date': fields.Datetime.now(),
        })
        
        # Verify QR code is set
        self.assertTrue(
            self.invoice.jofotara_qr_code,
            "Invoice should have QR code"
        )
        
        # Render the report
        report = self.env.ref('account.account_invoices')
        html, _ = report._render_qweb_html(self.invoice.ids)
        html_str = html.decode('utf-8')
        
        # Verify the HTML contains the validated message
        self.assertIn(
            'ISTD Validated Invoice',
            html_str,
            "Report should contain 'ISTD Validated Invoice' text"
        )
        
        # Verify the HTML does NOT contain the warning message
        self.assertNotIn(
            'Not yet validated by ISTD',
            html_str,
            "Report should not contain warning when QR code is present"
        )
        
        # Verify ISTD reference is displayed
        self.assertIn(
            'ISTD-2025-123456',
            html_str,
            "Report should display ISTD reference number"
        )
    
    def test_invoice_failed_status_shows_error(self):
        """Test invoice with failed status shows error message"""
        # Set invoice to failed status with error message
        self.invoice.write({
            'jofotara_status': 'failed',
            'jofotara_error_message': 'Invalid tax rate for line 1',
        })
        
        # Render the report
        report = self.env.ref('account.account_invoices')
        html, _ = report._render_qweb_html(self.invoice.ids)
        html_str = html.decode('utf-8')
        
        # Verify the HTML contains the warning message
        self.assertIn(
            'Not yet validated by ISTD',
            html_str,
            "Report should contain warning message for failed status"
        )
        
        # Verify the HTML contains the failed status
        self.assertIn(
            'Submission Failed',
            html_str,
            "Report should show 'Submission Failed' status"
        )
    
    def test_invoice_submitting_status(self):
        """Test invoice with submitting status shows appropriate message"""
        # Set invoice to submitting status
        self.invoice.write({
            'jofotara_status': 'submitting',
        })
        
        # Render the report
        report = self.env.ref('account.account_invoices')
        html, _ = report._render_qweb_html(self.invoice.ids)
        html_str = html.decode('utf-8')
        
        # Verify the HTML contains the submitting status
        self.assertIn(
            'Submission in Progress',
            html_str,
            "Report should show 'Submission in Progress' status"
        )
    
    def test_invoice_disabled_status(self):
        """Test invoice with disabled status shows appropriate message"""
        # Set invoice to disabled status
        self.invoice.write({
            'jofotara_status': 'disabled',
        })
        
        # Render the report
        report = self.env.ref('account.account_invoices')
        html, _ = report._render_qweb_html(self.invoice.ids)
        html_str = html.decode('utf-8')
        
        # Verify the HTML contains the disabled status
        self.assertIn(
            'JoFotara Integration Disabled',
            html_str,
            "Report should show 'Integration Disabled' status"
        )
    
    def test_qr_code_size_in_template(self):
        """Test that QR code size meets minimum requirements"""
        # Add QR code to invoice
        self.invoice.write({
            'jofotara_qr_code': self.test_qr_code,
            'jofotara_status': 'validated',
        })
        
        # Render the report
        report = self.env.ref('account.account_invoices')
        html, _ = report._render_qweb_html(self.invoice.ids)
        html_str = html.decode('utf-8')
        
        # Verify the HTML contains the QR code image with proper size
        # The template specifies 75px x 75px (approximately 2cm at 96 DPI)
        self.assertIn(
            'width: 75px',
            html_str,
            "QR code should have width of 75px (minimum 2cm)"
        )
        self.assertIn(
            'height: 75px',
            html_str,
            "QR code should have height of 75px (minimum 2cm)"
        )
        self.assertIn(
            'min-width: 75px',
            html_str,
            "QR code should have min-width of 75px"
        )
        self.assertIn(
            'min-height: 75px',
            html_str,
            "QR code should have min-height of 75px"
        )
    
    def test_qr_code_text_display(self):
        """Test that QR code text is displayed for verification"""
        # Add QR code with text to invoice
        qr_text = 'ISTD|1234567890|INV/2025/0001|2025-01-15|1160.00|160.00'
        self.invoice.write({
            'jofotara_qr_code': self.test_qr_code,
            'jofotara_qr_text': qr_text,
            'jofotara_status': 'validated',
        })
        
        # Render the report
        report = self.env.ref('account.account_invoices')
        html, _ = report._render_qweb_html(self.invoice.ids)
        html_str = html.decode('utf-8')
        
        # Verify the HTML contains the QR code text
        self.assertIn(
            qr_text,
            html_str,
            "Report should display QR code text for verification"
        )
        
        # Verify it's in a collapsible details element
        self.assertIn(
            '<details>',
            html_str,
            "QR code text should be in a collapsible details element"
        )
        self.assertIn(
            'QR Code Data',
            html_str,
            "QR code text section should have 'QR Code Data' label"
        )
