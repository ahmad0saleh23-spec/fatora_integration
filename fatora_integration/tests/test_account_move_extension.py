# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Unit tests for account.move model extension (Task 8.1)

Tests verify that all required JoFotara fields are properly added to the invoice model
and that the computed field for retry button visibility works correctly.

Validates Requirements: 3.7, 4.2, 4.3, 4.4, 4.6, 10.1, 10.2
"""

from odoo.tests.common import TransactionCase


class TestAccountMoveExtension(TransactionCase):
    """Test suite for account.move JoFotara extension"""
    
    def setUp(self):
        super().setUp()
        self.AccountMove = self.env['account.move']
        
        # Create a test partner
        self.partner = self.env['res.partner'].create({
            'name': 'Test Customer',
            'email': 'test@example.com',
        })
        
        # Create a test product
        self.product = self.env['product.product'].create({
            'name': 'Test Product',
            'list_price': 100.0,
        })
    
    def test_jofotara_fields_exist(self):
        """Test that all JoFotara fields are present on account.move model"""
        # Create a test invoice
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'quantity': 1,
                'price_unit': 100.0,
            })],
        })
        
        # Verify all required fields exist
        self.assertTrue(hasattr(invoice, 'jofotara_status'))
        self.assertTrue(hasattr(invoice, 'jofotara_qr_code'))
        self.assertTrue(hasattr(invoice, 'jofotara_qr_text'))
        self.assertTrue(hasattr(invoice, 'jofotara_submission_date'))
        self.assertTrue(hasattr(invoice, 'jofotara_validation_date'))
        self.assertTrue(hasattr(invoice, 'jofotara_error_message'))
        self.assertTrue(hasattr(invoice, 'jofotara_istd_reference'))
        self.assertTrue(hasattr(invoice, 'jofotara_can_retry'))
    
    def test_jofotara_status_default_value(self):
        """Test that jofotara_status has correct default value"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'quantity': 1,
                'price_unit': 100.0,
            })],
        })
        
        self.assertEqual(invoice.jofotara_status, 'not_submitted')
    
    def test_jofotara_status_values(self):
        """Test that jofotara_status accepts all valid values"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'quantity': 1,
                'price_unit': 100.0,
            })],
        })
        
        valid_statuses = [
            'not_submitted',
            'submitting',
            'submitted',
            'validated',
            'failed',
            'disabled'
        ]
        
        for status in valid_statuses:
            invoice.write({'jofotara_status': status})
            self.assertEqual(invoice.jofotara_status, status)
    
    def test_jofotara_can_retry_computation_failed_status(self):
        """Test that jofotara_can_retry is True when status is 'failed' and invoice is posted"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'quantity': 1,
                'price_unit': 100.0,
            })],
        })
        
        # Post the invoice
        invoice.action_post()
        
        # Set status to failed
        invoice.write({'jofotara_status': 'failed'})
        
        # Verify can_retry is True
        self.assertTrue(invoice.jofotara_can_retry)
    
    def test_jofotara_can_retry_computation_not_failed(self):
        """Test that jofotara_can_retry is False when status is not 'failed'"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'quantity': 1,
                'price_unit': 100.0,
            })],
        })
        
        # Post the invoice
        invoice.action_post()
        
        # Test various non-failed statuses
        for status in ['not_submitted', 'submitting', 'submitted', 'validated', 'disabled']:
            invoice.write({'jofotara_status': status})
            self.assertFalse(invoice.jofotara_can_retry)
    
    def test_jofotara_can_retry_computation_draft_invoice(self):
        """Test that jofotara_can_retry is False when invoice is in draft state"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'quantity': 1,
                'price_unit': 100.0,
            })],
        })
        
        # Set status to failed but keep invoice in draft
        invoice.write({'jofotara_status': 'failed'})
        
        # Verify can_retry is False because invoice is not posted
        self.assertFalse(invoice.jofotara_can_retry)
    
    def test_jofotara_status_field_indexed(self):
        """Test that jofotara_status field has an index"""
        field = self.AccountMove._fields['jofotara_status']
        self.assertTrue(field.index, "jofotara_status should be indexed")
    
    def test_jofotara_istd_reference_field_indexed(self):
        """Test that jofotara_istd_reference field has an index"""
        field = self.AccountMove._fields['jofotara_istd_reference']
        self.assertTrue(field.index, "jofotara_istd_reference should be indexed")
    
    def test_jofotara_qr_code_attachment(self):
        """Test that jofotara_qr_code field is configured as attachment"""
        field = self.AccountMove._fields['jofotara_qr_code']
        self.assertTrue(field.attachment, "jofotara_qr_code should be stored as attachment")
    
    def test_jofotara_fields_readonly(self):
        """Test that JoFotara fields are readonly"""
        # Check that fields are marked as readonly
        readonly_fields = [
            'jofotara_status',
            'jofotara_qr_code',
            'jofotara_qr_text',
            'jofotara_submission_date',
            'jofotara_validation_date',
            'jofotara_error_message',
            'jofotara_istd_reference',
        ]
        
        for field_name in readonly_fields:
            field = self.AccountMove._fields[field_name]
            self.assertTrue(field.readonly, f"{field_name} should be readonly")
    
    def test_jofotara_fields_can_be_written_programmatically(self):
        """Test that JoFotara fields can be written programmatically despite being readonly"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'quantity': 1,
                'price_unit': 100.0,
            })],
        })
        
        # Test writing to readonly fields programmatically
        test_data = {
            'jofotara_status': 'validated',
            'jofotara_qr_text': 'TEST_QR_CODE',
            'jofotara_error_message': 'Test error',
            'jofotara_istd_reference': 'ISTD-2025-12345',
        }
        
        invoice.write(test_data)
        
        self.assertEqual(invoice.jofotara_status, 'validated')
        self.assertEqual(invoice.jofotara_qr_text, 'TEST_QR_CODE')
        self.assertEqual(invoice.jofotara_error_message, 'Test error')
        self.assertEqual(invoice.jofotara_istd_reference, 'ISTD-2025-12345')


class TestPrepareJoFotaraPayload(TransactionCase):
    """Test suite for _prepare_jofotara_payload() method (Task 10.1)"""
    
    def setUp(self):
        super().setUp()
        self.AccountMove = self.env['account.move']
        
        # Set up company tax ID
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.company_tax_id',
            '1234567890'
        )
        
        # Create test company with full details
        self.company = self.env.company
        self.company.write({
            'name': 'Test Company',
            'street': '123 Test Street',
            'city': 'Amman',
            'country_id': self.env.ref('base.jo').id,
        })
        
        # Create B2B partner (company)
        self.b2b_partner = self.env['res.partner'].create({
            'name': 'B2B Customer Ltd',
            'is_company': True,
            'vat': '0987654321',
            'street': '456 Business Ave',
            'city': 'Amman',
            'country_id': self.env.ref('base.jo').id,
        })
        
        # Create B2C partner (individual)
        self.b2c_partner = self.env['res.partner'].create({
            'name': 'John Doe',
            'is_company': False,
        })
        
        # Create B2G partner (government)
        gov_tag = self.env['res.partner.category'].create({
            'name': 'Government Entity'
        })
        self.b2g_partner = self.env['res.partner'].create({
            'name': 'Ministry of Finance',
            'is_company': True,
            'vat': '1111111111',
            'street': '789 Government St',
            'city': 'Amman',
            'country_id': self.env.ref('base.jo').id,
            'category_id': [(4, gov_tag.id)],
        })
        
        # Create test product
        self.product = self.env['product.product'].create({
            'name': 'Test Product',
            'list_price': 100.0,
        })
        
        # Create Jordan VAT tax (16%)
        self.tax_16 = self.env['account.tax'].create({
            'name': 'Jordan VAT 16%',
            'amount': 16.0,
            'amount_type': 'percent',
            'type_tax_use': 'sale',
        })
    
    def test_prepare_payload_b2b_invoice(self):
        """Test payload preparation for B2B invoice"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.b2b_partner.id,
            'invoice_date': '2025-01-15',
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 10,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        payload = invoice._prepare_jofotara_payload()
        
        # Verify header structure
        self.assertIn('header', payload)
        self.assertIn('lines', payload)
        self.assertIn('summary', payload)
        
        # Verify header content
        header = payload['header']
        self.assertEqual(header['invoice_type'], 'B2B')
        self.assertEqual(header['currency'], 'JOD')
        self.assertIn('invoice_number', header)
        self.assertIn('invoice_date', header)
        
        # Verify supplier info
        supplier = header['supplier']
        self.assertEqual(supplier['tax_id'], '1234567890')
        self.assertEqual(supplier['name'], 'Test Company')
        self.assertEqual(supplier['city'], 'Amman')
        
        # Verify customer info (B2B should have full details)
        customer = header['customer']
        self.assertEqual(customer['name'], 'B2B Customer Ltd')
        self.assertEqual(customer['tax_id'], '0987654321')
        self.assertEqual(customer['address'], '456 Business Ave')
        self.assertEqual(customer['city'], 'Amman')
        
        # Verify lines
        self.assertEqual(len(payload['lines']), 1)
        line = payload['lines'][0]
        self.assertEqual(line['line_number'], 1)
        self.assertEqual(line['description'], 'Test Product')
        self.assertEqual(line['quantity'], 10.0)
        self.assertEqual(line['unit_price'], 100.0)
        self.assertEqual(line['tax_rate'], 16.0)
        
        # Verify summary
        summary = payload['summary']
        self.assertEqual(summary['subtotal'], 1000.0)
        self.assertGreater(summary['total_tax'], 0)
        self.assertGreater(summary['total_amount'], summary['subtotal'])
    
    def test_prepare_payload_b2c_invoice(self):
        """Test payload preparation for B2C invoice"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.b2c_partner.id,
            'invoice_date': '2025-01-15',
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 50.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        payload = invoice._prepare_jofotara_payload()
        
        # Verify invoice type
        self.assertEqual(payload['header']['invoice_type'], 'B2C')
        
        # Verify customer info (B2C should have minimal details)
        customer = payload['header']['customer']
        self.assertEqual(customer['name'], 'John Doe')
        self.assertEqual(customer['tax_id'], '')
        self.assertEqual(customer['address'], '')
        self.assertEqual(customer['city'], '')
    
    def test_prepare_payload_b2g_invoice(self):
        """Test payload preparation for B2G invoice"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.b2g_partner.id,
            'invoice_date': '2025-01-15',
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 5,
                'price_unit': 200.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        payload = invoice._prepare_jofotara_payload()
        
        # Verify invoice type
        self.assertEqual(payload['header']['invoice_type'], 'B2G')
        
        # Verify customer info (B2G should have full details)
        customer = payload['header']['customer']
        self.assertEqual(customer['name'], 'Ministry of Finance')
        self.assertEqual(customer['tax_id'], '1111111111')
        self.assertEqual(customer['address'], '789 Government St')
    
    def test_prepare_payload_multiple_lines(self):
        """Test payload preparation with multiple invoice lines"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.b2b_partner.id,
            'invoice_date': '2025-01-15',
            'invoice_line_ids': [
                (0, 0, {
                    'product_id': self.product.id,
                    'name': 'Product 1',
                    'quantity': 2,
                    'price_unit': 100.0,
                    'tax_ids': [(6, 0, [self.tax_16.id])],
                }),
                (0, 0, {
                    'product_id': self.product.id,
                    'name': 'Product 2',
                    'quantity': 3,
                    'price_unit': 50.0,
                    'tax_ids': [(6, 0, [self.tax_16.id])],
                }),
            ],
        })
        invoice.action_post()
        
        payload = invoice._prepare_jofotara_payload()
        
        # Verify number of lines
        self.assertEqual(len(payload['lines']), 2)
        
        # Verify line numbers are sequential
        self.assertEqual(payload['lines'][0]['line_number'], 1)
        self.assertEqual(payload['lines'][1]['line_number'], 2)
        
        # Verify line details
        self.assertEqual(payload['lines'][0]['description'], 'Product 1')
        self.assertEqual(payload['lines'][0]['quantity'], 2.0)
        self.assertEqual(payload['lines'][1]['description'], 'Product 2')
        self.assertEqual(payload['lines'][1]['quantity'], 3.0)
    
    def test_prepare_payload_with_discount(self):
        """Test payload preparation with line discount"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.b2b_partner.id,
            'invoice_date': '2025-01-15',
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Discounted Product',
                'quantity': 10,
                'price_unit': 100.0,
                'discount': 10.0,  # 10% discount
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        payload = invoice._prepare_jofotara_payload()
        
        # Verify discount is calculated
        line = payload['lines'][0]
        expected_discount = 100.0 * 10 * 10.0 / 100.0  # 100 JOD
        self.assertEqual(line['discount'], expected_discount)
    
    def test_prepare_payload_no_tax(self):
        """Test payload preparation for invoice line without tax"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.b2b_partner.id,
            'invoice_date': '2025-01-15',
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Tax-free Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [],
            })],
        })
        invoice.action_post()
        
        payload = invoice._prepare_jofotara_payload()
        
        # Verify tax rate and amount are zero
        line = payload['lines'][0]
        self.assertEqual(line['tax_rate'], 0.0)
        self.assertEqual(line['tax_amount'], 0.0)
    
    def test_prepare_payload_json_serializable(self):
        """Test that payload is JSON serializable"""
        import json
        
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.b2b_partner.id,
            'invoice_date': '2025-01-15',
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        payload = invoice._prepare_jofotara_payload()
        
        # Should not raise an exception
        json_str = json.dumps(payload)
        self.assertIsInstance(json_str, str)
        
        # Verify it can be parsed back
        parsed = json.loads(json_str)
        self.assertEqual(parsed['header']['invoice_type'], 'B2B')



class TestActionPost(TransactionCase):
    """Test suite for action_post() override (Task 10.8)"""
    
    def setUp(self):
        super().setUp()
        self.AccountMove = self.env['account.move']
        
        # Create test partner
        self.partner = self.env['res.partner'].create({
            'name': 'Test Customer',
            'is_company': True,
            'vat': '0987654321',
        })
        
        # Create test product
        self.product = self.env['product.product'].create({
            'name': 'Test Product',
            'list_price': 100.0,
        })
        
        # Create Jordan VAT tax (16%)
        self.tax_16 = self.env['account.tax'].create({
            'name': 'Jordan VAT 16%',
            'amount': 16.0,
            'amount_type': 'percent',
            'type_tax_use': 'sale',
        })
        
        # Set up minimal configuration
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.company_tax_id',
            '1234567890'
        )
    
    def test_action_post_calls_parent(self):
        """Test that action_post() calls parent method and invoice is posted"""
        # Disable integration to avoid submission
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.enabled',
            'False'
        )
        
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        
        # Verify invoice is in draft state
        self.assertEqual(invoice.state, 'draft')
        
        # Call action_post
        invoice.action_post()
        
        # Verify invoice is posted (parent method was called)
        self.assertEqual(invoice.state, 'posted')
    
    def test_action_post_integration_disabled(self):
        """Test that action_post() sets status to 'disabled' when integration is disabled"""
        # Disable integration
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.enabled',
            'False'
        )
        
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        
        # Call action_post
        invoice.action_post()
        
        # Verify status is set to disabled
        self.assertEqual(invoice.jofotara_status, 'disabled')
    
    def test_action_post_only_processes_customer_invoices(self):
        """Test that action_post() only processes out_invoice and out_refund"""
        # Disable integration to avoid submission
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.enabled',
            'False'
        )
        
        # Test with vendor bill (in_invoice) - should not process
        vendor_bill = self.AccountMove.create({
            'move_type': 'in_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        
        vendor_bill.action_post()
        
        # Verify status remains 'not_submitted' (not processed)
        self.assertEqual(vendor_bill.jofotara_status, 'not_submitted')
    
    def test_action_post_handles_exceptions_gracefully(self):
        """Test that action_post() handles exceptions without blocking invoice posting"""
        # Enable integration but don't configure API (will cause error)
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.enabled',
            'True'
        )
        # Clear API configuration to force error
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.api_endpoint',
            ''
        )
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.api_token',
            ''
        )
        
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        
        # Call action_post - should not raise exception
        invoice.action_post()
        
        # Verify invoice is still posted despite JoFotara error
        self.assertEqual(invoice.state, 'posted')
        
        # Verify status is set to failed
        self.assertEqual(invoice.jofotara_status, 'failed')
        
        # Verify error message is set
        self.assertTrue(invoice.jofotara_error_message)
        self.assertIn('configuration', invoice.jofotara_error_message.lower())
    
    def test_action_post_processes_multiple_invoices(self):
        """Test that action_post() processes multiple invoices in batch"""
        # Disable integration to avoid submission
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.enabled',
            'False'
        )
        
        # Create multiple invoices
        invoices = self.AccountMove.create([
            {
                'move_type': 'out_invoice',
                'partner_id': self.partner.id,
                'invoice_line_ids': [(0, 0, {
                    'product_id': self.product.id,
                    'name': 'Test Product',
                    'quantity': 1,
                    'price_unit': 100.0,
                    'tax_ids': [(6, 0, [self.tax_16.id])],
                })],
            },
            {
                'move_type': 'out_invoice',
                'partner_id': self.partner.id,
                'invoice_line_ids': [(0, 0, {
                    'product_id': self.product.id,
                    'name': 'Test Product',
                    'quantity': 2,
                    'price_unit': 50.0,
                    'tax_ids': [(6, 0, [self.tax_16.id])],
                })],
            },
        ])
        
        # Call action_post on multiple invoices
        invoices.action_post()
        
        # Verify all invoices are posted
        for invoice in invoices:
            self.assertEqual(invoice.state, 'posted')
            self.assertEqual(invoice.jofotara_status, 'disabled')
    
    def test_action_post_returns_parent_result(self):
        """Test that action_post() returns the result from parent method"""
        # Disable integration to avoid submission
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.enabled',
            'False'
        )
        
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        
        # Call action_post and capture result
        result = invoice.action_post()
        
        # Verify result is returned (should be False or True depending on Odoo version)
        # The important thing is that it doesn't return None or raise an exception
        self.assertIsNotNone(result)



class TestRetryJoFotaraSubmission(TransactionCase):
    """Test suite for retry_jofotara_submission() method (Task 10.9)"""
    
    def setUp(self):
        super().setUp()
        self.AccountMove = self.env['account.move']
        
        # Create test partner
        self.partner = self.env['res.partner'].create({
            'name': 'Test Customer',
            'is_company': True,
            'vat': '0987654321',
        })
        
        # Create test product
        self.product = self.env['product.product'].create({
            'name': 'Test Product',
            'list_price': 100.0,
        })
        
        # Create Jordan VAT tax (16%)
        self.tax_16 = self.env['account.tax'].create({
            'name': 'Jordan VAT 16%',
            'amount': 16.0,
            'amount_type': 'percent',
            'type_tax_use': 'sale',
        })
        
        # Set up minimal configuration
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.company_tax_id',
            '1234567890'
        )
        
        # Disable integration by default
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.enabled',
            'False'
        )
    
    def test_retry_resets_error_message(self):
        """Test that retry_jofotara_submission() resets the error message"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Set invoice to failed status with error message
        invoice.write({
            'jofotara_status': 'failed',
            'jofotara_error_message': 'Previous error message'
        })
        
        # Call retry
        invoice.retry_jofotara_submission()
        
        # Verify error message is reset (False or empty)
        self.assertFalse(invoice.jofotara_error_message)
    
    def test_retry_resets_status(self):
        """Test that retry_jofotara_submission() resets the status to not_submitted"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Set invoice to failed status
        invoice.write({
            'jofotara_status': 'failed',
            'jofotara_error_message': 'Test error'
        })
        
        # Call retry
        invoice.retry_jofotara_submission()
        
        # Verify status is reset (will be 'disabled' after submit_to_jofotara since integration is disabled)
        self.assertIn(invoice.jofotara_status, ['not_submitted', 'disabled'])
    
    def test_retry_posts_message_to_chatter(self):
        """Test that retry_jofotara_submission() posts a message to the chatter"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Set invoice to failed status
        invoice.write({
            'jofotara_status': 'failed',
            'jofotara_error_message': 'Test error'
        })
        
        # Get initial message count
        initial_message_count = len(invoice.message_ids)
        
        # Call retry
        invoice.retry_jofotara_submission()
        
        # Verify a new message was posted
        self.assertGreater(len(invoice.message_ids), initial_message_count)
        
        # Verify message content contains "Retrying"
        latest_message = invoice.message_ids[0]
        self.assertIn('Retrying', latest_message.body)
    
    def test_retry_creates_audit_log(self):
        """Test that retry_jofotara_submission() creates an audit log entry"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Set invoice to failed status
        invoice.write({
            'jofotara_status': 'failed',
            'jofotara_error_message': 'Test error'
        })
        
        # Get initial audit log count
        initial_log_count = self.env['jofotara.audit.log'].search_count([
            ('invoice_id', '=', invoice.id),
            ('operation', '=', 'retry_submission')
        ])
        
        # Call retry
        invoice.retry_jofotara_submission()
        
        # Verify a new audit log entry was created
        final_log_count = self.env['jofotara.audit.log'].search_count([
            ('invoice_id', '=', invoice.id),
            ('operation', '=', 'retry_submission')
        ])
        self.assertEqual(final_log_count, initial_log_count + 1)
    
    def test_retry_calls_submit_to_jofotara(self):
        """Test that retry_jofotara_submission() calls submit_to_jofotara()"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Set invoice to failed status
        invoice.write({
            'jofotara_status': 'failed',
            'jofotara_error_message': 'Test error'
        })
        
        # Call retry
        result = invoice.retry_jofotara_submission()
        
        # Verify result is a dict (returned from submit_to_jofotara)
        self.assertIsInstance(result, dict)
        self.assertIn('success', result)
        self.assertIn('message', result)
    
    def test_retry_increments_retry_count(self):
        """Test that retry_jofotara_submission() tracks retry attempts"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Set invoice to failed status
        invoice.write({
            'jofotara_status': 'failed',
            'jofotara_error_message': 'Test error'
        })
        
        # Call retry multiple times
        invoice.retry_jofotara_submission()
        invoice.write({'jofotara_status': 'failed'})  # Reset to failed
        invoice.retry_jofotara_submission()
        invoice.write({'jofotara_status': 'failed'})  # Reset to failed
        invoice.retry_jofotara_submission()
        
        # Verify retry count in audit logs
        retry_count = self.env['jofotara.audit.log'].search_count([
            ('invoice_id', '=', invoice.id),
            ('operation', '=', 'retry_submission')
        ])
        self.assertEqual(retry_count, 3)
    
    def test_retry_returns_result_from_submit(self):
        """Test that retry_jofotara_submission() returns the result from submit_to_jofotara()"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Set invoice to failed status
        invoice.write({
            'jofotara_status': 'failed',
            'jofotara_error_message': 'Test error'
        })
        
        # Call retry
        result = invoice.retry_jofotara_submission()
        
        # Verify result structure matches submit_to_jofotara() return value
        self.assertIsInstance(result, dict)
        self.assertIn('success', result)
        self.assertIn('message', result)
        
        # Since integration is disabled, success should be False
        self.assertFalse(result['success'])
        self.assertIn('disabled', result['message'].lower())



class TestArchivalLogic(TransactionCase):
    """Test suite for archival logic (Task 13.1)"""
    
    def setUp(self):
        super().setUp()
        self.AccountMove = self.env['account.move']
        
        # Create test partner
        self.partner = self.env['res.partner'].create({
            'name': 'Test Customer',
            'is_company': True,
            'vat': '0987654321',
        })
        
        # Create test product
        self.product = self.env['product.product'].create({
            'name': 'Test Product',
            'list_price': 100.0,
        })
        
        # Create Jordan VAT tax (16%)
        self.tax_16 = self.env['account.tax'].create({
            'name': 'Jordan VAT 16%',
            'amount': 16.0,
            'amount_type': 'percent',
            'type_tax_use': 'sale',
        })
        
        # Set up minimal configuration
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.company_tax_id',
            '1234567890'
        )
    
    def test_validated_invoice_write_protection(self):
        """Test that validated invoices cannot be modified (Requirement 11.2)"""
        from odoo.exceptions import UserError
        
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Mark invoice as validated
        invoice.write({'jofotara_status': 'validated'})
        
        # Attempt to modify invoice should raise UserError
        with self.assertRaises(UserError) as context:
            invoice.write({'partner_id': self.partner.id})
        
        # Verify error message mentions validation
        self.assertIn('validated by ISTD', str(context.exception))
    
    def test_validated_invoice_jofotara_fields_can_be_updated(self):
        """Test that JoFotara-specific fields can still be updated on validated invoices"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Mark invoice as validated
        invoice.write({'jofotara_status': 'validated'})
        
        # JoFotara fields should still be updatable (no exception)
        invoice.write({
            'jofotara_qr_text': 'Updated QR text',
            'jofotara_istd_reference': 'ISTD-2025-99999'
        })
        
        # Verify updates were applied
        self.assertEqual(invoice.jofotara_qr_text, 'Updated QR text')
        self.assertEqual(invoice.jofotara_istd_reference, 'ISTD-2025-99999')
    
    def test_validated_invoice_system_fields_can_be_updated(self):
        """Test that system/technical fields can be updated on validated invoices"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Mark invoice as validated
        invoice.write({'jofotara_status': 'validated'})
        
        # System fields should be updatable (no exception)
        # Note: write_date and write_uid are automatically updated by Odoo
        # We can test message_follower_ids as a proxy for system fields
        initial_follower_count = len(invoice.message_follower_ids)
        
        # This should not raise an exception
        invoice.message_subscribe(partner_ids=[self.partner.id])
        
        # Verify the operation succeeded
        self.assertGreaterEqual(len(invoice.message_follower_ids), initial_follower_count)
    
    def test_non_validated_invoice_can_be_modified(self):
        """Test that non-validated invoices can still be modified normally"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        
        # Invoice is in draft state, should be modifiable
        new_partner = self.env['res.partner'].create({
            'name': 'New Customer',
        })
        
        # This should not raise an exception
        invoice.write({'partner_id': new_partner.id})
        
        # Verify update was applied
        self.assertEqual(invoice.partner_id.id, new_partner.id)
    
    def test_store_jofotara_attachments_creates_request_attachment(self):
        """Test that _store_jofotara_attachments creates request payload attachment (Requirement 11.3, 16.1)"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Prepare test payload and response
        payload = {'test': 'request_data'}
        response = {'success': True, 'test': 'response_data'}
        
        # Call _store_jofotara_attachments
        invoice._store_jofotara_attachments(payload, response)
        
        # Verify request attachment was created
        request_attachments = self.env['ir.attachment'].search([
            ('res_model', '=', 'account.move'),
            ('res_id', '=', invoice.id),
            ('name', 'ilike', 'jofotara_request_%')
        ])
        
        self.assertGreater(len(request_attachments), 0, "Request attachment should be created")
        
        # Verify attachment content
        request_attachment = request_attachments[0]
        self.assertIn('jofotara_request_', request_attachment.name)
        self.assertEqual(request_attachment.mimetype, 'application/json')
    
    def test_store_jofotara_attachments_creates_response_attachment(self):
        """Test that _store_jofotara_attachments creates response attachment (Requirement 11.3, 16.2)"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Prepare test payload and response
        payload = {'test': 'request_data'}
        response = {'success': True, 'test': 'response_data'}
        
        # Call _store_jofotara_attachments
        invoice._store_jofotara_attachments(payload, response)
        
        # Verify response attachment was created
        response_attachments = self.env['ir.attachment'].search([
            ('res_model', '=', 'account.move'),
            ('res_id', '=', invoice.id),
            ('name', 'ilike', 'jofotara_response_%')
        ])
        
        self.assertGreater(len(response_attachments), 0, "Response attachment should be created")
        
        # Verify attachment content
        response_attachment = response_attachments[0]
        self.assertIn('jofotara_response_', response_attachment.name)
        self.assertEqual(response_attachment.mimetype, 'application/json')
    
    def test_store_jofotara_attachments_creates_qr_code_attachment(self):
        """Test that _store_jofotara_attachments creates QR code attachment (Requirement 16.5)"""
        import base64
        
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Prepare test payload and response with QR code
        payload = {'test': 'request_data'}
        # Create a simple base64 encoded string as QR code
        qr_code_data = base64.b64encode(b'fake_qr_code_image_data').decode('utf-8')
        response = {
            'success': True,
            'qr_code': qr_code_data,
            'test': 'response_data'
        }
        
        # Call _store_jofotara_attachments
        invoice._store_jofotara_attachments(payload, response)
        
        # Verify QR code attachment was created
        qr_attachments = self.env['ir.attachment'].search([
            ('res_model', '=', 'account.move'),
            ('res_id', '=', invoice.id),
            ('name', 'ilike', 'jofotara_qr_code_%')
        ])
        
        self.assertGreater(len(qr_attachments), 0, "QR code attachment should be created")
        
        # Verify attachment content
        qr_attachment = qr_attachments[0]
        self.assertIn('jofotara_qr_code_', qr_attachment.name)
        self.assertEqual(qr_attachment.mimetype, 'image/png')
    
    def test_store_jofotara_attachments_naming_convention(self):
        """Test that attachments follow the naming convention with timestamps (Requirement 16.4)"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Prepare test payload and response
        payload = {'test': 'request_data'}
        response = {'success': True, 'test': 'response_data'}
        
        # Call _store_jofotara_attachments
        invoice._store_jofotara_attachments(payload, response)
        
        # Verify attachments follow naming convention
        attachments = self.env['ir.attachment'].search([
            ('res_model', '=', 'account.move'),
            ('res_id', '=', invoice.id),
            ('name', 'ilike', 'jofotara_%')
        ])
        
        for attachment in attachments:
            # Verify name contains timestamp pattern (YYYY-MM-DD_HH-MM-SS)
            self.assertRegex(
                attachment.name,
                r'jofotara_(request|response)_\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}\.json',
                f"Attachment name '{attachment.name}' should follow naming convention"
            )
    
    def test_store_jofotara_attachments_linked_to_invoice(self):
        """Test that attachments are properly linked to the invoice record (Requirement 16.3)"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Prepare test payload and response
        payload = {'test': 'request_data'}
        response = {'success': True, 'test': 'response_data'}
        
        # Call _store_jofotara_attachments
        invoice._store_jofotara_attachments(payload, response)
        
        # Verify attachments are linked to the invoice
        attachments = self.env['ir.attachment'].search([
            ('res_model', '=', 'account.move'),
            ('res_id', '=', invoice.id),
            ('name', 'ilike', 'jofotara_%')
        ])
        
        for attachment in attachments:
            self.assertEqual(attachment.res_model, 'account.move')
            self.assertEqual(attachment.res_id, invoice.id)
    
    def test_store_jofotara_attachments_handles_errors_gracefully(self):
        """Test that _store_jofotara_attachments handles errors without raising exceptions"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Call with invalid data (should not raise exception)
        try:
            invoice._store_jofotara_attachments(None, None)
            # If we get here, the method handled the error gracefully
            success = True
        except Exception:
            success = False
        
        self.assertTrue(success, "_store_jofotara_attachments should handle errors gracefully")
    
    def test_attachments_accessible_from_invoice_form(self):
        """Test that attachments are accessible from the invoice (Requirement 16.6)"""
        invoice = self.AccountMove.create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': self.product.id,
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
                'tax_ids': [(6, 0, [self.tax_16.id])],
            })],
        })
        invoice.action_post()
        
        # Prepare test payload and response
        payload = {'test': 'request_data'}
        response = {'success': True, 'test': 'response_data'}
        
        # Call _store_jofotara_attachments
        invoice._store_jofotara_attachments(payload, response)
        
        # Verify attachments can be accessed through the invoice
        # In Odoo, attachments are accessible via the attachment_ids field or through search
        attachments = self.env['ir.attachment'].search([
            ('res_model', '=', 'account.move'),
            ('res_id', '=', invoice.id),
            ('name', 'ilike', 'jofotara_%')
        ])
        
        self.assertGreater(len(attachments), 0, "Attachments should be accessible from invoice")
        
        # Verify we can read attachment data
        for attachment in attachments:
            self.assertTrue(attachment.datas, "Attachment data should be readable")
