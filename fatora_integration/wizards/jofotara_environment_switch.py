# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError
import logging

_logger = logging.getLogger(__name__)


class JoFotaraEnvironmentSwitch(models.TransientModel):
    """
    Wizard for confirming environment switching in JoFatora integration.
    
    This wizard provides a confirmation dialog when administrators attempt to
    switch between test and production environments. It displays appropriate
    warnings based on the target environment to prevent accidental switches.
    
    Validates Requirements: 9.5
    """
    
    _name = 'jofotara.environment.switch'
    _description = 'JoFatora Environment Switch Confirmation'
    
    current_environment = fields.Selection(
        [('test', 'Test'), ('production', 'Production')],
        string='Current Environment',
        readonly=True,
        help='The current environment setting'
    )
    
    target_environment = fields.Selection(
        [('test', 'Test'), ('production', 'Production')],
        string='Target Environment',
        readonly=True,
        help='The environment you are switching to'
    )
    
    warning_message = fields.Html(
        string='Warning',
        compute='_compute_warning_message',
        help='Warning message about the environment switch'
    )
    
    @api.depends('current_environment', 'target_environment')
    def _compute_warning_message(self):
        """
        Compute the warning message based on the target environment.
        
        Displays different warnings for:
        - Switching to production: Strong warning about live tax reporting
        - Switching to test: Information about test mode limitations
        """
        for wizard in self:
            if wizard.target_environment == 'production':
                # Strong warning for production switch
                wizard.warning_message = _('''
                    <div class="alert alert-danger" role="alert">
                        <h4 class="alert-heading"><i class="fa fa-exclamation-triangle"></i> Warning: Switching to Production Environment</h4>
                        <p><strong>You are about to switch to the PRODUCTION environment.</strong></p>
                        <hr/>
                        <p>This means:</p>
                        <ul>
                            <li><strong>All invoices will be submitted to ISTD for official tax reporting</strong></li>
                            <li>Submissions will affect your company's tax compliance records</li>
                            <li>QR codes issued will be official and legally binding</li>
                            <li>You cannot undo submissions made in production mode</li>
                        </ul>
                        <p class="mb-0"><strong>Please ensure:</strong></p>
                        <ul>
                            <li>You have tested the integration thoroughly in test mode</li>
                            <li>Your API credentials are correct for production</li>
                            <li>You have authorization to make this change</li>
                        </ul>
                    </div>
                ''')
            elif wizard.target_environment == 'test':
                # Informational message for test switch
                wizard.warning_message = _('''
                    <div class="alert alert-warning" role="alert">
                        <h4 class="alert-heading"><i class="fa fa-info-circle"></i> Switching to Test Environment</h4>
                        <p><strong>You are about to switch to the TEST environment.</strong></p>
                        <hr/>
                        <p>This means:</p>
                        <ul>
                            <li>Invoices will be submitted to the ISTD test server only</li>
                            <li>Submissions will NOT be reported for tax compliance</li>
                            <li>QR codes issued are for testing purposes only</li>
                            <li>This mode is intended for testing and development</li>
                        </ul>
                        <p class="mb-0"><strong>Note:</strong> Remember to switch back to Production when ready for live operations.</p>
                    </div>
                ''')
            else:
                wizard.warning_message = _('<p>No environment change detected.</p>')
    
    def action_confirm_switch(self):
        """
        Confirm the environment switch and update the configuration.
        
        This method:
        1. Validates that the user has confirmed the switch
        2. Updates the environment configuration parameter
        3. Updates the API endpoint to match the new environment
        4. Logs the environment change
        5. Displays a success notification
        6. Returns to the settings page
        
        Returns:
            dict: Action to return to settings or close wizard
            
        Validates Requirements: 9.5
        """
        self.ensure_one()
        
        if not self.target_environment:
            raise UserError(_('Target environment is not specified.'))
        
        # Get the config parameters
        IrConfigParameter = self.env['ir.config_parameter'].sudo()
        
        # Update environment setting
        IrConfigParameter.set_param(
            'fatora_integration.environment',
            self.target_environment
        )
        
        # Update API endpoint to match the new environment
        # Get the appropriate endpoint for the target environment
        settings = self.env['res.config.settings'].create({})
        new_endpoint = settings.get_api_endpoint(self.target_environment)
        
        IrConfigParameter.set_param(
            'fatora_integration.api_endpoint',
            new_endpoint
        )
        
        # Log the environment change
        _logger.info(
            f'JoFatora environment switched from {self.current_environment} to {self.target_environment} '
            f'by user {self.env.user.name} (ID: {self.env.user.id})'
        )
        
        # Display success notification
        message = _(
            'Environment successfully switched to <strong>%s</strong>. '
            'API endpoint updated to: %s'
        ) % (self.target_environment.upper(), new_endpoint)
        
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Environment Switched'),
                'message': message,
                'type': 'success',
                'sticky': False,
                'next': {
                    'type': 'ir.actions.act_window_close',
                },
            }
        }
    
    def action_cancel(self):
        """
        Cancel the environment switch and close the wizard.
        
        Returns:
            dict: Action to close the wizard
        """
        return {'type': 'ir.actions.act_window_close'}
