# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
import json
import re
from datetime import datetime, timedelta


class JoFotaraAuditLog(models.Model):
    """
    Audit log for all JoFotara API interactions.
    Stores complete transaction history for compliance and troubleshooting.
    Retention period: 7 years minimum (Jordan tax compliance requirement).
    """
    _name = 'jofotara.audit.log'
    _description = 'JoFotara API Audit Log'
    _order = 'timestamp desc'
    _rec_name = 'operation'
    
    # Core fields
    invoice_id = fields.Many2one(
        'account.move',
        string='Invoice',
        required=True,
        ondelete='cascade',
        index=True,
        help='Related invoice for this API call'
    )
    
    timestamp = fields.Datetime(
        string='Timestamp',
        default=fields.Datetime.now,
        required=True,
        index=True,
        help='When the API call occurred'
    )
    
    operation = fields.Selection([
        ('test_connection', 'Test Connection'),
        ('submit_invoice', 'Submit Invoice'),
        ('retry_submission', 'Retry Submission')
    ], string='Operation', required=True, help='Type of API operation')
    
    # Request/Response data
    request_payload = fields.Text(
        string='Request Payload',
        help='JSON request sent to API (with masked Bearer token)'
    )
    
    response_status = fields.Integer(
        string='HTTP Status',
        help='HTTP status code from API response'
    )
    
    response_body = fields.Text(
        string='Response Body',
        help='Complete API response'
    )
    
    # Status tracking
    success = fields.Boolean(
        string='Success',
        default=False,
        help='Whether the operation succeeded'
    )
    
    error_message = fields.Text(
        string='Error Message',
        help='Error details if operation failed'
    )
    
    retry_count = fields.Integer(
        string='Retry Count',
        default=0,
        help='Number of retry attempts made'
    )
    
    # Computed fields for display
    invoice_number = fields.Char(
        string='Invoice Number',
        related='invoice_id.name',
        store=True,
        readonly=True
    )
    
    operation_display = fields.Char(
        string='Operation',
        compute='_compute_operation_display',
        store=True
    )
    
    @api.depends('operation', 'retry_count')
    def _compute_operation_display(self):
        """Compute display name for operation including retry count"""
        for record in self:
            operation_names = {
                'test_connection': 'Test Connection',
                'submit_invoice': 'Submit Invoice',
                'retry_submission': 'Retry Submission'
            }
            display = operation_names.get(record.operation, record.operation)
            if record.retry_count > 0:
                display += f' (Retry {record.retry_count})'
            record.operation_display = display
    
    @api.model
    def log_api_call(self, invoice, operation, request, response, success, error=None, retry_count=0):
        """
        Create an audit log entry for an API call.
        
        Args:
            invoice: account.move record
            operation: str - 'test_connection', 'submit_invoice', or 'retry_submission'
            request: dict - Request data sent to API
            response: dict - Response received from API (or None if request failed)
            success: bool - Whether the operation succeeded
            error: str - Error message if operation failed
            retry_count: int - Number of retry attempts
            
        Returns:
            jofotara.audit.log record
        """
        # Mask sensitive data in request
        masked_request = self.mask_sensitive_data(request)
        
        # Prepare log values
        values = {
            'invoice_id': invoice.id,
            'timestamp': fields.Datetime.now(),
            'operation': operation,
            'request_payload': json.dumps(masked_request, indent=2) if masked_request else None,
            'success': success,
            'error_message': error,
            'retry_count': retry_count,
        }
        
        # Add response data if available
        if response:
            values['response_status'] = response.get('status_code', 0)
            values['response_body'] = json.dumps(response, indent=2) if isinstance(response, dict) else str(response)
        
        # Create log entry
        return self.create(values)
    
    @api.model
    def mask_sensitive_data(self, data):
        """
        Remove Bearer tokens and other sensitive data from logs.
        
        Args:
            data: dict or str - Data to mask
            
        Returns:
            dict or str - Data with sensitive information masked
        """
        if not data:
            return data
        
        # Convert to JSON string if dict
        if isinstance(data, dict):
            data_str = json.dumps(data)
        else:
            data_str = str(data)
        
        # Mask Bearer tokens in Authorization headers
        # Pattern: "Bearer <token>" or "bearer <token>"
        data_str = re.sub(
            r'(Bearer\s+)([A-Za-z0-9\-._~+/]+=*)',
            r'\1***MASKED***',
            data_str,
            flags=re.IGNORECASE
        )
        
        # Mask tokens in jofotara_api_token fields
        data_str = re.sub(
            r'("jofotara_api_token"\s*:\s*")([^"]+)(")',
            r'\1***MASKED***\3',
            data_str
        )
        
        # Mask tokens in api_token fields
        data_str = re.sub(
            r'("api_token"\s*:\s*")([^"]+)(")',
            r'\1***MASKED***\3',
            data_str
        )
        
        # Convert back to dict if original was dict
        if isinstance(data, dict):
            try:
                return json.loads(data_str)
            except json.JSONDecodeError:
                return {'masked_data': data_str}
        
        return data_str
    
    @api.model
    def get_invoice_logs(self, invoice_id):
        """
        Retrieve all audit logs for a specific invoice.
        
        Args:
            invoice_id: int - ID of the invoice
            
        Returns:
            jofotara.audit.log recordset
        """
        return self.search([
            ('invoice_id', '=', invoice_id)
        ], order='timestamp desc')
    
    @api.model
    def cleanup_old_logs(self):
        """
        Clean up audit logs older than 7 years.
        This method should be called by a scheduled action (cron job).
        
        Returns:
            int - Number of logs deleted
        """
        # Calculate cutoff date (7 years ago)
        cutoff_date = datetime.now() - timedelta(days=7*365)
        
        # Find old logs
        old_logs = self.search([
            ('timestamp', '<', cutoff_date)
        ])
        
        count = len(old_logs)
        old_logs.unlink()
        
        return count
    
    def name_get(self):
        """Custom display name for audit log records"""
        result = []
        for record in self:
            name = f"{record.operation_display} - {record.invoice_number} - {record.timestamp}"
            result.append((record.id, name))
        return result
