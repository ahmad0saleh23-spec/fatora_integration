# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.tests import TransactionCase
from datetime import datetime, timedelta
import json


class TestJoFotaraAuditLog(TransactionCase):
    """Test cases for JoFotara Audit Log model"""
    
    def setUp(self):
        super().setUp()
        
        # Create a test invoice
        self.partner = self.env['res.partner'].create({
            'name': 'Test Customer',
            'email': 'test@example.com',
        })
        
        self.invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.partner.id,
            'invoice_date': datetime.now().date(),
            'invoice_line_ids': [(0, 0, {
                'name': 'Test Product',
                'quantity': 1,
                'price_unit': 100.0,
            })],
        })
        
        self.audit_log_model = self.env['jofotara.audit.log']
    
    def test_log_api_call_success(self):
        """Test creating a successful API call log entry"""
        request = {
            'invoice_number': 'INV/2025/0001',
            'amount': 100.0,
        }
        
        response = {
            'status_code': 200,
            'qr_code': 'test_qr_code',
            'reference': 'ISTD-123456',
        }
        
        log = self.audit_log_model.log_api_call(
            invoice=self.invoice,
            operation='submit_invoice',
            request=request,
            response=response,
            success=True,
            error=None,
            retry_count=0
        )
        
        self.assertTrue(log.exists())
        self.assertEqual(log.invoice_id, self.invoice)
        self.assertEqual(log.operation, 'submit_invoice')
        self.assertTrue(log.success)
        self.assertEqual(log.response_status, 200)
        self.assertEqual(log.retry_count, 0)
        self.assertIn('INV/2025/0001', log.request_payload)
    
    def test_log_api_call_failure(self):
        """Test creating a failed API call log entry"""
        request = {
            'invoice_number': 'INV/2025/0002',
        }
        
        response = {
            'status_code': 400,
            'error': 'Validation error',
        }
        
        log = self.audit_log_model.log_api_call(
            invoice=self.invoice,
            operation='submit_invoice',
            request=request,
            response=response,
            success=False,
            error='Invoice validation failed',
            retry_count=0
        )
        
        self.assertTrue(log.exists())
        self.assertFalse(log.success)
        self.assertEqual(log.response_status, 400)
        self.assertEqual(log.error_message, 'Invoice validation failed')
    
    def test_mask_sensitive_data_bearer_token(self):
        """Test that Bearer tokens are masked in logs"""
        data = {
            'headers': {
                'Authorization': 'Bearer abc123def456ghi789',
            },
            'invoice_number': 'INV/2025/0003',
        }
        
        masked = self.audit_log_model.mask_sensitive_data(data)
        
        # Check that token is masked
        self.assertIn('***MASKED***', json.dumps(masked))
        self.assertNotIn('abc123def456ghi789', json.dumps(masked))
        
        # Check that other data is preserved
        self.assertIn('INV/2025/0003', json.dumps(masked))
    
    def test_mask_sensitive_data_api_token_field(self):
        """Test that api_token fields are masked"""
        data = {
            'jofotara_api_token': 'secret_token_12345',
            'api_token': 'another_secret',
            'invoice_number': 'INV/2025/0004',
        }
        
        masked = self.audit_log_model.mask_sensitive_data(data)
        
        # Check that tokens are masked
        masked_str = json.dumps(masked)
        self.assertIn('***MASKED***', masked_str)
        self.assertNotIn('secret_token_12345', masked_str)
        self.assertNotIn('another_secret', masked_str)
        
        # Check that other data is preserved
        self.assertIn('INV/2025/0004', masked_str)
    
    def test_mask_sensitive_data_string_input(self):
        """Test masking with string input"""
        data_str = 'Authorization: Bearer xyz789abc123'
        
        masked = self.audit_log_model.mask_sensitive_data(data_str)
        
        self.assertIn('***MASKED***', masked)
        self.assertNotIn('xyz789abc123', masked)
    
    def test_get_invoice_logs(self):
        """Test retrieving logs for a specific invoice"""
        # Create multiple log entries
        for i in range(3):
            self.audit_log_model.log_api_call(
                invoice=self.invoice,
                operation='submit_invoice',
                request={'attempt': i},
                response={'status_code': 200},
                success=True,
                retry_count=i
            )
        
        # Retrieve logs
        logs = self.audit_log_model.get_invoice_logs(self.invoice.id)
        
        self.assertEqual(len(logs), 3)
        # Check they're ordered by timestamp descending
        self.assertEqual(logs[0].retry_count, 2)
        self.assertEqual(logs[2].retry_count, 0)
    
    def test_operation_display_with_retry(self):
        """Test operation display name includes retry count"""
        log = self.audit_log_model.create({
            'invoice_id': self.invoice.id,
            'operation': 'retry_submission',
            'retry_count': 2,
            'success': False,
        })
        
        self.assertIn('Retry 2', log.operation_display)
    
    def test_operation_display_without_retry(self):
        """Test operation display name without retry count"""
        log = self.audit_log_model.create({
            'invoice_id': self.invoice.id,
            'operation': 'submit_invoice',
            'retry_count': 0,
            'success': True,
        })
        
        self.assertEqual(log.operation_display, 'Submit Invoice')
        self.assertNotIn('Retry', log.operation_display)
    
    def test_cleanup_old_logs(self):
        """Test cleanup of logs older than 7 years"""
        # Create an old log (8 years ago)
        old_date = datetime.now() - timedelta(days=8*365)
        old_log = self.audit_log_model.create({
            'invoice_id': self.invoice.id,
            'operation': 'submit_invoice',
            'timestamp': old_date,
            'success': True,
        })
        
        # Create a recent log
        recent_log = self.audit_log_model.create({
            'invoice_id': self.invoice.id,
            'operation': 'submit_invoice',
            'success': True,
        })
        
        # Run cleanup
        deleted_count = self.audit_log_model.cleanup_old_logs()
        
        # Check that old log was deleted
        self.assertFalse(old_log.exists())
        # Check that recent log still exists
        self.assertTrue(recent_log.exists())
        # Check count
        self.assertEqual(deleted_count, 1)
    
    def test_name_get(self):
        """Test custom display name for audit log records"""
        log = self.audit_log_model.create({
            'invoice_id': self.invoice.id,
            'operation': 'submit_invoice',
            'success': True,
        })
        
        name = log.name_get()[0][1]
        
        self.assertIn('Submit Invoice', name)
        self.assertIn(self.invoice.name, name)
        self.assertIn(str(log.timestamp), name)
    
    def test_log_with_retry_count(self):
        """Test logging with retry count"""
        log = self.audit_log_model.log_api_call(
            invoice=self.invoice,
            operation='retry_submission',
            request={'retry': True},
            response={'status_code': 200},
            success=True,
            retry_count=3
        )
        
        self.assertEqual(log.retry_count, 3)
        self.assertIn('Retry 3', log.operation_display)
    
    def test_log_without_response(self):
        """Test logging when request fails before getting response"""
        log = self.audit_log_model.log_api_call(
            invoice=self.invoice,
            operation='submit_invoice',
            request={'invoice': 'data'},
            response=None,
            success=False,
            error='Connection timeout'
        )
        
        self.assertFalse(log.success)
        self.assertEqual(log.error_message, 'Connection timeout')
        self.assertEqual(log.response_status, 0)
