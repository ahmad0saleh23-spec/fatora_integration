# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Test suite for submit_to_jofotara() method.
Validates Requirements: 3.1, 3.7, 4.1, 4.2, 4.3, 4.4, 6.1, 6.2, 6.3, 6.4, 7.1
"""

from odoo.tests import TransactionCase, tagged
from unittest.mock import patch, MagicMock
from datetime import date


@tagged('post_install', '-at_install', 'jofotara')
class TestSubmitToJofotara(TransactionCase):
    """Test the submit_to_jofotara() method implementation"""
    
    def setUp(self):
        super().setUp()
        
        # Create test company
        self.company = self.env['res.company'].create({
            'name': 'Test Company',
            'street': '123 Test Street',
            'city': 'Amman',
            'country_id': self.env.ref('base.jo').id,
        })
        
        # Create test partner
        self.partner = self.env['res.partner'].create({
            'name': 'Test Customer',
            'vat': '1234567890',
            'street': '456 Customer Street',
            'city': 'Amman',
            'country_id': self.env.ref('base.jo').id,
            'is_company': True,
        })
        
        # Create test product
        self.product = self.env['product.product'].create({
            'name': 'Test Product',
            'list_price': 100.0,
        })
        
        # Create test tax (16% VAT)
        self.tax = self.env['account.tax'].create({
            'name': 'Jordan VAT 16%',
            'amount': 16.0,
            'amount_type': 'percent',
            'type_tax_use': 'sale',
        })
        
        # Configure JoFotara settings
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.enabled', 'True'
        )
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.api_endpoint', 'https://api.test.jofotara.gov.jo/v1'
        )
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.api_token', 'test_bearer_token_12345'
        )
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.company_tax_id', '9876543210'
        )
    
    def _create_test_invoice(self):
        """Helper method to create a test invoice"""
        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'company_id': self.company.id,
            'invoice_date': date.today(),
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 10.0,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax.id])],
            })],
        })
        return invoice
    
    @patch('fatora_integration.lib.jofotara_api_client.JoFotaraAPIClient.submit_invoice')
    def test_submit_to_jofotara_success(self, mock_submit):
        """Test successful invoice submission to JoFotara"""
        # Mock successful API response
        mock_submit.return_value = {
            'success': True,
            'qr_code': 'base64_encoded_qr_image_data',
            'qr_text': 'ISTD|9876543210|INV/2025/0001|2025-02-09|1160.00|160.00',
            'reference': 'ISTD-2025-123456',
            'validation_date': '2025-02-09T10:30:00Z'
        }
        
        # Create and post invoice
        invoice = self._create_test_invoice()
        invoice.action_post()
        
        # Submit to JoFotara
        result = invoice.submit_to_jofotara()
        
        # Verify result
        self.assertTrue(result['success'])
        self.assertIn('ISTD', result['message'])
        
        # Verify invoice status updated
        self.assertEqual(invoice.jofotara_status, 'validated')
        self.assertTrue(invoice.jofotara_qr_text)
        self.assertTrue(invoice.jofotara_istd_reference)
        self.assertTrue(invoice.jofotara_validation_date)
        
        # Verify audit log created
        logs = self.env['jofotara.audit.log'].search([
            ('invoice_id', '=', invoice.id)
        ])
        self.assertTrue(logs)
        self.assertTrue(logs[0].success)
    
    @patch('fatora_integration.lib.jofotara_api_client.JoFotaraAPIClient.submit_invoice')
    def test_submit_to_jofotara_api_error(self, mock_submit):
        """Test invoice submission with API error"""
        # Mock API error response
        mock_submit.return_value = {
            'success': False,
            'error': 'Invalid tax rate for line 1'
        }
        
        # Create and post invoice
        invoice = self._create_test_invoice()
        invoice.action_post()
        
        # Submit to JoFotara
        result = invoice.submit_to_jofotara()
        
        # Verify result
        self.assertFalse(result['success'])
        self.assertIn('Invalid tax rate', result['message'])
        
        # Verify invoice status updated
        self.assertEqual(invoice.jofotara_status, 'failed')
        self.assertTrue(invoice.jofotara_error_message)
        
        # Verify audit log created
        logs = self.env['jofotara.audit.log'].search([
            ('invoice_id', '=', invoice.id)
        ])
        self.assertTrue(logs)
        self.assertFalse(logs[0].success)
    
    def test_submit_to_jofotara_integration_disabled(self):
        """Test submission when integration is disabled"""
        # Disable integration
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.enabled', 'False'
        )
        
        # Create and post invoice
        invoice = self._create_test_invoice()
        invoice.action_post()
        
        # Submit to JoFotara
        result = invoice.submit_to_jofotara()
        
        # Verify result
        self.assertFalse(result['success'])
        self.assertIn('disabled', result['message'])
        
        # Verify invoice status
        self.assertEqual(invoice.jofotara_status, 'disabled')
    
    def test_submit_to_jofotara_validation_error(self):
        """Test submission with validation errors"""
        # Create invoice with missing required fields
        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'company_id': self.company.id,
            # Missing invoice_date
            'invoice_line_ids': [],  # No lines
        })
        
        # Submit to JoFotara
        result = invoice.submit_to_jofotara()
        
        # Verify result
        self.assertFalse(result['success'])
        self.assertIn('Validation failed', result['message'])
        
        # Verify invoice status
        self.assertEqual(invoice.jofotara_status, 'failed')
        self.assertTrue(invoice.jofotara_error_message)
    
    def test_submit_to_jofotara_missing_configuration(self):
        """Test submission with missing configuration"""
        # Remove API token
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.api_token', ''
        )
        
        # Create and post invoice
        invoice = self._create_test_invoice()
        invoice.action_post()
        
        # Submit to JoFotara
        result = invoice.submit_to_jofotara()
        
        # Verify result
        self.assertFalse(result['success'])
        self.assertIn('configuration', result['message'].lower())
        
        # Verify invoice status
        self.assertEqual(invoice.jofotara_status, 'failed')
    
    @patch('fatora_integration.lib.jofotara_api_client.JoFotaraAPIClient.submit_invoice')
    def test_submit_to_jofotara_qr_validation_error(self, mock_submit):
        """Test submission with invalid QR code"""
        # Mock API response with invalid QR code
        mock_submit.return_value = {
            'success': True,
            'qr_code': 'base64_encoded_qr_image_data',
            'qr_text': 'INVALID_QR_FORMAT',  # Invalid format
            'reference': 'ISTD-2025-123456',
            'validation_date': '2025-02-09T10:30:00Z'
        }
        
        # Create and post invoice
        invoice = self._create_test_invoice()
        invoice.action_post()
        
        # Submit to JoFotara
        result = invoice.submit_to_jofotara()
        
        # Verify result
        self.assertFalse(result['success'])
        self.assertIn('QR code', result['message'])
        
        # Verify invoice status
        self.assertEqual(invoice.jofotara_status, 'failed')
    
    @patch('fatora_integration.lib.jofotara_api_client.JoFotaraAPIClient.submit_invoice')
    def test_submit_to_jofotara_chatter_messages(self, mock_submit):
        """Test that chatter messages are posted during submission"""
        # Mock successful API response
        mock_submit.return_value = {
            'success': True,
            'qr_code': 'base64_encoded_qr_image_data',
            'qr_text': 'ISTD|9876543210|INV/2025/0001|2025-02-09|1160.00|160.00',
            'reference': 'ISTD-2025-123456',
            'validation_date': '2025-02-09T10:30:00Z'
        }
        
        # Create and post invoice
        invoice = self._create_test_invoice()
        invoice.action_post()
        
        # Submit to JoFotara
        invoice.submit_to_jofotara()
        
        # Verify messages were posted
        messages = invoice.message_ids
        self.assertTrue(messages)
        
        # Check for submission and validation messages
        message_bodies = [msg.body for msg in messages]
        submission_found = any('submitted to JoFotara' in str(body) for body in message_bodies)
        validation_found = any('validated by ISTD' in str(body) for body in message_bodies)
        
        self.assertTrue(submission_found, "Submission message not found in chatter")
        self.assertTrue(validation_found, "Validation message not found in chatter")
