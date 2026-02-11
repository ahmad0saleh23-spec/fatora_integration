# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError
import logging

_logger = logging.getLogger(__name__)


class JoFotaraBatchSubmit(models.TransientModel):
    """
    Wizard for batch submission of invoices to JoFotara.
    
    This wizard allows users to submit multiple invoices to JoFotara in a single
    operation, with progress tracking and detailed reporting of success/failure counts.
    
    The wizard processes invoices sequentially, handling individual failures without
    stopping the batch, and provides a comprehensive summary at the end.
    
    Validates Requirements: 12.2, 12.3, 12.4, 12.5, 12.6
    """
    _name = 'jofotara.batch.submit'
    _description = 'JoFotara Batch Submit Wizard'

    # Invoice Selection
    invoice_ids = fields.Many2many(
        'account.move',
        string='Invoices',
        domain=[('move_type', 'in', ['out_invoice', 'out_refund']), ('state', '=', 'posted')],
        help='Invoices to submit to JoFotara'
    )
    
    # Progress Tracking Fields
    state = fields.Selection([
        ('draft', 'Draft'),
        ('in_progress', 'In Progress'),
        ('done', 'Done')
    ], string='State', default='draft', readonly=True,
       help='Current state of the batch submission process')
    
    total_count = fields.Integer(
        string='Total Invoices',
        readonly=True,
        help='Total number of invoices to process'
    )
    
    processed_count = fields.Integer(
        string='Processed',
        default=0,
        readonly=True,
        help='Number of invoices processed so far'
    )
    
    success_count = fields.Integer(
        string='Successful',
        default=0,
        readonly=True,
        help='Number of invoices successfully submitted and validated'
    )
    
    failed_count = fields.Integer(
        string='Failed',
        default=0,
        readonly=True,
        help='Number of invoices that failed submission'
    )
    
    skipped_count = fields.Integer(
        string='Skipped',
        default=0,
        readonly=True,
        help='Number of invoices skipped (already validated or invalid)'
    )
    
    current_invoice_id = fields.Many2one(
        'account.move',
        string='Current Invoice',
        readonly=True,
        help='Invoice currently being processed'
    )
    
    progress_percentage = fields.Float(
        string='Progress',
        compute='_compute_progress_percentage',
        store=True,
        help='Percentage of invoices processed'
    )
    
    error_log = fields.Text(
        string='Error Log',
        readonly=True,
        help='Detailed log of errors encountered during batch submission'
    )
    
    summary_message = fields.Text(
        string='Summary',
        readonly=True,
        help='Summary of batch submission results'
    )
    
    @api.depends('total_count', 'processed_count')
    def _compute_progress_percentage(self):
        """
        Compute the progress percentage based on processed and total counts.
        
        Returns a value between 0 and 100 representing the percentage of
        invoices that have been processed.
        """
        for wizard in self:
            if wizard.total_count > 0:
                wizard.progress_percentage = (wizard.processed_count / wizard.total_count) * 100.0
            else:
                wizard.progress_percentage = 0.0
    
    @api.model
    def default_get(self, fields_list):
        """
        Override default_get to populate invoice_ids from context.
        
        When the wizard is launched from the invoice list view with selected
        invoices, this method retrieves those invoices from the context and
        sets them as the default value for invoice_ids.
        
        Args:
            fields_list (list): List of field names to get defaults for
            
        Returns:
            dict: Default values for the wizard fields
        """
        res = super(JoFotaraBatchSubmit, self).default_get(fields_list)
        
        # Get selected invoices from context
        active_ids = self.env.context.get('active_ids', [])
        active_model = self.env.context.get('active_model', '')
        
        if active_model == 'account.move' and active_ids:
            # Filter to only include posted customer invoices
            invoices = self.env['account.move'].browse(active_ids).filtered(
                lambda inv: inv.move_type in ('out_invoice', 'out_refund') and 
                           inv.state == 'posted'
            )
            
            if invoices:
                res['invoice_ids'] = [(6, 0, invoices.ids)]
                res['total_count'] = len(invoices)
        
        return res
    
    def submit_batch(self):
        """
        Process invoices sequentially and submit them to JoFotara.
        
        This method implements the core batch submission logic:
        1. Validates the batch (checks size limit, integration enabled, etc.)
        2. Updates wizard state to 'in_progress'
        3. Processes each invoice sequentially
        4. Handles individual failures without stopping the batch
        5. Tracks success and failure counts
        6. Generates a comprehensive summary
        7. Updates wizard state to 'done'
        
        The method processes invoices one at a time to avoid overwhelming the
        JoFotara API and to provide real-time progress updates to the user.
        
        Individual invoice failures do not stop the batch - the wizard continues
        processing remaining invoices and logs all errors for review.
        
        Returns:
            dict: Action to reload the wizard form showing progress and results
            
        Validates Requirements: 12.2, 12.3, 12.4, 12.5, 12.6
        """
        self.ensure_one()
        
        _logger.info(f"Starting batch submission for {len(self.invoice_ids)} invoices")
        
        # Step 1: Validate the batch
        validation_result = self._validate_batch()
        if not validation_result['valid']:
            raise UserError(validation_result['message'])
        
        # Step 2: Update wizard state to 'in_progress'
        self.write({
            'state': 'in_progress',
            'processed_count': 0,
            'success_count': 0,
            'failed_count': 0,
            'skipped_count': 0,
            'error_log': '',
            'summary_message': ''
        })
        
        # Commit the state change so user sees the progress immediately
        self.env.cr.commit()
        
        # Step 3: Process each invoice sequentially
        error_messages = []
        
        for invoice in self.invoice_ids:
            try:
                # Update current invoice being processed
                self.write({
                    'current_invoice_id': invoice.id
                })
                self.env.cr.commit()
                
                _logger.info(f"Processing invoice {invoice.name} ({self.processed_count + 1}/{self.total_count})")
                
                # Step 4: Handle individual failures without stopping batch
                result = self._process_single_invoice(invoice, error_messages)
                
                # Step 5: Track success and failure counts
                if result == 'success':
                    self.success_count += 1
                elif result == 'failed':
                    self.failed_count += 1
                elif result == 'skipped':
                    self.skipped_count += 1
                
                # Update processed count
                self.processed_count += 1
                
                # Commit after each invoice to show progress
                self.env.cr.commit()
                
            except Exception as e:
                # Log unexpected exceptions but continue processing
                error_msg = f"Unexpected error processing invoice {invoice.name}: {str(e)}"
                _logger.error(error_msg, exc_info=True)
                error_messages.append(error_msg)
                
                self.failed_count += 1
                self.processed_count += 1
                
                # Try to update invoice status
                try:
                    invoice.write({
                        'jofotara_status': 'failed',
                        'jofotara_error_message': error_msg
                    })
                except Exception as write_error:
                    _logger.error(f"Failed to update invoice status: {write_error}")
                
                self.env.cr.commit()
        
        # Step 6: Generate comprehensive summary
        summary = self._generate_summary(error_messages)
        
        # Step 7: Update wizard state to 'done'
        self.write({
            'state': 'done',
            'current_invoice_id': False,
            'error_log': '\n'.join(error_messages) if error_messages else 'No errors',
            'summary_message': summary
        })
        
        _logger.info(f"Batch submission completed: {self.success_count} successful, "
                    f"{self.failed_count} failed, {self.skipped_count} skipped")
        
        # Return action to reload the wizard form showing results
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'jofotara.batch.submit',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
            'context': self.env.context,
        }
    
    def _validate_batch(self):
        """
        Validate the batch before processing.
        
        Checks:
        1. At least one invoice is selected
        2. Batch size doesn't exceed 100 invoices (Requirement 12.6)
        3. JoFotara integration is enabled
        4. Required configuration is present
        
        Returns:
            dict: {'valid': bool, 'message': str}
        """
        # Check if invoices are selected
        if not self.invoice_ids:
            return {
                'valid': False,
                'message': _('No invoices selected. Please select at least one invoice to submit.')
            }
        
        # Check batch size limit (Requirement 12.6)
        if len(self.invoice_ids) > 100:
            return {
                'valid': False,
                'message': _('Batch size limit exceeded. You can only submit up to 100 invoices '
                           'at once. You selected %d invoices. Please reduce your selection.') % len(self.invoice_ids)
            }
        
        # Check if JoFotara integration is enabled
        jofotara_enabled = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.enabled', 'False'
        )
        
        if jofotara_enabled.lower() != 'true':
            return {
                'valid': False,
                'message': _('JoFotara integration is disabled. Please enable it in Settings → Accounting → JoFotara Government Integration.')
            }
        
        # Check required configuration
        api_endpoint = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.api_endpoint', ''
        )
        bearer_token = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.api_token', ''
        )
        company_tax_id = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.company_tax_id', ''
        )
        
        if not api_endpoint or not bearer_token or not company_tax_id:
            return {
                'valid': False,
                'message': _('JoFotara configuration is incomplete. Please configure API endpoint, '
                           'token, and company tax ID in Settings → Accounting → JoFotara Government Integration.')
            }
        
        return {'valid': True, 'message': ''}
    
    def _process_single_invoice(self, invoice, error_messages):
        """
        Process a single invoice submission.
        
        Args:
            invoice (account.move): Invoice to process
            error_messages (list): List to append error messages to
            
        Returns:
            str: 'success', 'failed', or 'skipped'
        """
        try:
            # Skip invoices that are already validated
            if invoice.jofotara_status == 'validated':
                _logger.info(f"Skipping invoice {invoice.name} - already validated")
                return 'skipped'
            
            # Skip invoices that are currently being submitted
            if invoice.jofotara_status == 'submitting':
                _logger.info(f"Skipping invoice {invoice.name} - already being submitted")
                return 'skipped'
            
            # Submit invoice
            _logger.info(f"Submitting invoice {invoice.name} to JoFotara")
            result = invoice.submit_to_jofotara()
            
            if result.get('success'):
                _logger.info(f"Invoice {invoice.name} submitted successfully")
                return 'success'
            else:
                error_msg = f"Invoice {invoice.name}: {result.get('message', 'Unknown error')}"
                _logger.warning(f"Invoice {invoice.name} submission failed: {result.get('message')}")
                error_messages.append(error_msg)
                return 'failed'
        
        except Exception as e:
            error_msg = f"Invoice {invoice.name}: {str(e)}"
            _logger.error(f"Error submitting invoice {invoice.name}: {e}", exc_info=True)
            error_messages.append(error_msg)
            return 'failed'
    
    def _generate_summary(self, error_messages):
        """
        Generate a comprehensive summary of the batch submission.
        
        Args:
            error_messages (list): List of error messages collected during processing
            
        Returns:
            str: Formatted summary message
        """
        summary_lines = []
        summary_lines.append(_('Batch Submission Completed'))
        summary_lines.append('=' * 50)
        summary_lines.append('')
        summary_lines.append(_('Results:'))
        summary_lines.append(_('  • Total invoices: %d') % self.total_count)
        summary_lines.append(_('  • Successfully submitted: %d') % self.success_count)
        summary_lines.append(_('  • Failed: %d') % self.failed_count)
        summary_lines.append(_('  • Skipped: %d') % self.skipped_count)
        summary_lines.append('')
        
        # Add success rate
        if self.total_count > 0:
            success_rate = (self.success_count / self.total_count) * 100
            summary_lines.append(_('Success Rate: %.1f%%') % success_rate)
        
        # Add error summary if there were failures
        if self.failed_count > 0 and error_messages:
            summary_lines.append('')
            summary_lines.append(_('Errors:'))
            for error in error_messages[:10]:  # Show first 10 errors
                summary_lines.append(f'  • {error}')
            
            if len(error_messages) > 10:
                summary_lines.append(f'  ... and {len(error_messages) - 10} more errors')
                summary_lines.append(_('  (See Error Log tab for complete details)'))
        
        return '\n'.join(summary_lines)
    
    def action_close(self):
        """
        Close the wizard and return to the invoice list view.
        
        Returns:
            dict: Action to close the wizard
        """
        return {'type': 'ir.actions.act_window_close'}
