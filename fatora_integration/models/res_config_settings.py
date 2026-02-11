# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
import base64
import logging

_logger = logging.getLogger(__name__)


class ResConfigSettings(models.TransientModel):
    """Configuration settings for JoFatora e-invoicing integration."""
    
    _inherit = 'res.config.settings'
    
    # JoFatora Integration Fields
    jofotara_enabled = fields.Boolean(
        string='Enable JoFatora Integration',
        config_parameter='fatora_integration.enabled',
        help='Enable automatic submission of invoices to Jordan\'s JoFatora e-invoicing system'
    )
    
    # Authentication Fields (ISTD Official Requirements)
    jofotara_client_id = fields.Char(
        string='Client ID (رقم المستخدم)',
        config_parameter='fatora_integration.client_id',
        help='Client ID (User Number) obtained from Device Linking screen in JoFotara portal'
    )
    
    jofotara_client_secret = fields.Char(
        string='Secret Key (المفتاح السري)',
        config_parameter='fatora_integration.client_secret',
        help='Secret Key obtained from Device Linking screen in JoFotara portal'
    )
    
    # API Configuration
    jofotara_api_endpoint = fields.Char(
        string='API Endpoint',
        config_parameter='fatora_integration.api_endpoint',
        help='Base URL for JoFatora API'
    )
    
    jofotara_environment = fields.Selection(
        [('test', 'Test'), ('production', 'Production')],
        string='Environment',
        config_parameter='fatora_integration.environment',
        default='test',
        help='Select Test for testing or Production for live submissions'
    )
    
    # Company Information
    jofotara_company_tax_id = fields.Char(
        string='Company Tax ID',
        config_parameter='fatora_integration.company_tax_id',
        help='Company\'s tax identification number registered with ISTD'
    )
    
    jofotara_branch_code = fields.Char(
        string='Branch Code',
        config_parameter='fatora_integration.branch_code',
        help='Branch code for multi-branch companies (leave empty if single branch)'
    )
    
    jofotara_company_registration_number = fields.Char(
        string='Company Registration Number',
        config_parameter='fatora_integration.company_registration_number',
        help='Company registration number with ISTD (optional)'
    )
    
    # Digital Certificate (Optional)
    jofotara_certificate_file = fields.Binary(
        string='Digital Certificate',
        attachment=True,
        help='Digital certificate for payload signing (optional but recommended)'
    )
    
    jofotara_certificate_password = fields.Char(
        string='Certificate Password',
        help='Password for digital certificate (if applicable)'
    )
    
    jofotara_enable_signing = fields.Boolean(
        string='Enable Payload Signing',
        config_parameter='fatora_integration.enable_signing',
        default=False,
        help='Sign invoice payloads with digital certificate'
    )
    
    # POS Offline Queue
    jofotara_enable_offline_queue = fields.Boolean(
        string='Enable Offline Queue',
        config_parameter='fatora_integration.enable_offline_queue',
        default=True,
        help='Queue POS invoices when offline and submit when connection restored'
    )
    
    jofotara_auto_retry_interval = fields.Integer(
        string='Auto-Retry Interval (minutes)',
        config_parameter='fatora_integration.auto_retry_interval',
        default=30,
        help='Automatically retry failed submissions every X minutes (0 to disable)'
    )
    
    # Connection Status
    jofotara_connection_status = fields.Char(
        string='Connection Status',
        readonly=True,
        compute='_compute_connection_status',
        help='Current connection status to JoFatora API'
    )
    
    # Default endpoint URLs (Official ISTD endpoints)
    JOFOTARA_TEST_ENDPOINT = 'https://backend-test.jofotara.gov.jo/core/invoices'
    JOFOTARA_PRODUCTION_ENDPOINT = 'https://backend.jofotara.gov.jo/core/invoices'
    
    @api.depends('jofotara_enabled', 'jofotara_client_id', 'jofotara_client_secret', 'jofotara_api_endpoint')
    def _compute_connection_status(self):
        """Compute the connection status display."""
        for record in self:
            if not record.jofotara_enabled:
                record.jofotara_connection_status = 'Disabled'
            elif not record.jofotara_client_id or not record.jofotara_client_secret:
                record.jofotara_connection_status = 'Not Configured (Client ID/Secret Key missing)'
            else:
                last_test = self.env['ir.config_parameter'].sudo().get_param(
                    'fatora_integration.last_connection_test', 'Ready'
                )
                record.jofotara_connection_status = last_test
    
    @api.model
    def get_values(self):
        """Override to decrypt Secret Key when loading settings."""
        res = super(ResConfigSettings, self).get_values()
        
        # Get encrypted Client Secret from config parameters
        encrypted_secret = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.client_secret', ''
        )
        
        # Decrypt Client Secret for display (if it exists and is encrypted)
        if encrypted_secret:
            res['jofotara_client_secret'] = self._decrypt_token(encrypted_secret)
        
        # Set default endpoint based on environment if not already set
        environment = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.environment', 'test'
        )
        endpoint = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.api_endpoint', ''
        )
        
        if not endpoint:
            res['jofotara_api_endpoint'] = self.get_api_endpoint(environment)
        
        return res
    
    def set_values(self):
        """Override to encrypt Secret Key before saving and validate required fields."""
        # Check if environment is being changed
        old_environment = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.environment', 'test'
        )
        
        # If environment is changing, trigger confirmation wizard
        if self.jofotara_enabled and self.jofotara_environment != old_environment:
            # Store the pending changes in context for the wizard
            return self._trigger_environment_switch_wizard(old_environment, self.jofotara_environment)
        
        super(ResConfigSettings, self).set_values()
        
        # Validate required fields if integration is enabled
        if self.jofotara_enabled:
            if not self.jofotara_client_id:
                raise ValidationError(_('Client ID is required when JoFotara integration is enabled.'))
            if not self.jofotara_client_secret:
                raise ValidationError(_('Secret Key is required when JoFotara integration is enabled.'))
            if not self.jofotara_company_tax_id:
                raise ValidationError(_('Company Tax ID is required when JoFotara integration is enabled.'))
        
        # Validate endpoint if provided
        if self.jofotara_api_endpoint:
            self._validate_endpoint(self.jofotara_api_endpoint)
        
        # Encrypt Secret Key before storing
        if self.jofotara_client_secret:
            encrypted_secret = self._encrypt_token(self.jofotara_client_secret)
            self.env['ir.config_parameter'].sudo().set_param(
                'fatora_integration.client_secret',
                encrypted_secret
            )
        
        # Set default endpoint if not provided
        if not self.jofotara_api_endpoint:
            default_endpoint = self.get_api_endpoint(self.jofotara_environment)
            self.env['ir.config_parameter'].sudo().set_param(
                'fatora_integration.api_endpoint',
                default_endpoint
            )
    
    def _encrypt_token(self, token):
        """
        Encrypt the Secret Key before storage.
        
        Args:
            token (str): Plain text Secret Key
            
        Returns:
            str: Encrypted token (base64 encoded)
        """
        if not token:
            return ''
        
        try:
            # Use base64 encoding as a simple encryption method
            # In production, consider using Odoo's cryptography utilities or Fernet
            encrypted = base64.b64encode(token.encode('utf-8')).decode('utf-8')
            return encrypted
        except Exception as e:
            _logger.error(f'Error encrypting token: {str(e)}')
            raise ValidationError(_('Failed to encrypt Secret Key. Please contact administrator.'))
    
    def _decrypt_token(self, encrypted_token):
        """
        Decrypt the Secret Key for use.
        
        Args:
            encrypted_token (str): Encrypted token (base64 encoded)
            
        Returns:
            str: Plain text Secret Key
        """
        if not encrypted_token:
            return ''
        
        try:
            # Decode base64 encrypted token
            decrypted = base64.b64decode(encrypted_token.encode('utf-8')).decode('utf-8')
            return decrypted
        except Exception as e:
            _logger.error(f'Error decrypting token: {str(e)}')
            # Return empty string if decryption fails (token might not be encrypted)
            return encrypted_token
    
    @api.model
    def get_api_endpoint(self, environment=None):
        """
        Get the appropriate API endpoint based on environment setting.
        
        This method returns the correct API endpoint URL based on the configured
        environment (test or production). It ensures that:
        - Test environment uses the ISTD test API endpoint
        - Production environment uses the ISTD production API endpoint
        - If a custom endpoint is configured, it validates and uses that instead
        
        Args:
            environment (str): 'test' or 'production'. If None, uses current setting.
            
        Returns:
            str: API endpoint URL
            
        Validates Requirements: 9.1, 9.2
        """
        if environment is None:
            environment = self.env['ir.config_parameter'].sudo().get_param(
                'fatora_integration.environment', 'test'
            )
        
        # Check if a custom endpoint is configured
        custom_endpoint = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.api_endpoint', ''
        )
        
        # If custom endpoint is set and differs from defaults, validate and use it
        if custom_endpoint and custom_endpoint not in [
            self.JOFOTARA_TEST_ENDPOINT,
            self.JOFOTARA_PRODUCTION_ENDPOINT
        ]:
            try:
                self._validate_endpoint(custom_endpoint)
                _logger.info(f'Using custom API endpoint: {custom_endpoint}')
                return custom_endpoint
            except ValidationError as e:
                _logger.warning(f'Custom endpoint validation failed: {str(e)}. Using default.')
        
        # Return default endpoint based on environment
        if environment == 'production':
            _logger.info(f'Using production API endpoint: {self.JOFOTARA_PRODUCTION_ENDPOINT}')
            return self.JOFOTARA_PRODUCTION_ENDPOINT
        else:
            _logger.info(f'Using test API endpoint: {self.JOFOTARA_TEST_ENDPOINT}')
            return self.JOFOTARA_TEST_ENDPOINT
    
    @api.model
    def get_current_api_endpoint(self):
        """
        Get the current API endpoint that should be used for API calls.
        
        This is a convenience method that returns the endpoint based on the
        current environment setting. It should be used when instantiating
        the API client to ensure the correct endpoint is always used.
        
        Returns:
            str: Current API endpoint URL based on environment setting
            
        Validates Requirements: 9.1, 9.2
        """
        environment = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.environment', 'test'
        )
        return self.get_api_endpoint(environment)
    
    def _validate_endpoint(self, endpoint):
        """
        Validate the API endpoint URL.
        
        This method ensures that the endpoint URL:
        - Is not empty
        - Uses HTTPS protocol for security (or HTTP for localhost/testing)
        - Has a valid URL structure
        - Does not contain query parameters or fragments
        - Has a valid domain name and path
        
        Args:
            endpoint (str): API endpoint URL to validate
            
        Raises:
            ValidationError: If endpoint is invalid
            
        Validates Requirements: 9.1, 9.2
        """
        if not endpoint:
            raise ValidationError(_('API Endpoint cannot be empty.'))
        
        # Check if URL starts with https:// or http:// (http allowed for localhost/testing)
        if not (endpoint.startswith('https://') or endpoint.startswith('http://')):
            raise ValidationError(_('API Endpoint must use HTTPS protocol (or HTTP for localhost testing).'))
        
        # If using HTTP, ensure it's localhost or 127.0.0.1 (for security)
        if endpoint.startswith('http://'):
            from urllib.parse import urlparse
            parsed = urlparse(endpoint)
            # Extract hostname without port
            hostname = parsed.hostname or parsed.netloc.split(':')[0]
            
            if not (hostname == 'localhost' or 
                    hostname == '127.0.0.1' or
                    hostname.startswith('192.168.') or  # Local network
                    hostname.startswith('10.')):  # Local network
                raise ValidationError(_(
                    'HTTP protocol is only allowed for localhost/local network testing. '
                    'Production endpoints must use HTTPS.'
                ))
            _logger.warning(f'Using HTTP endpoint for testing: {endpoint}')
        
        # Check for basic URL structure
        if len(endpoint) < 10:  # Minimum length for a valid URL
            raise ValidationError(_('API Endpoint URL is too short to be valid.'))
        
        # Check that URL doesn't contain query parameters or fragments
        if '?' in endpoint or '#' in endpoint:
            raise ValidationError(_('API Endpoint should not contain query parameters or fragments.'))
        
        # Check for valid domain structure (basic check)
        try:
            from urllib.parse import urlparse
            parsed = urlparse(endpoint)
            
            if not parsed.netloc:
                raise ValidationError(_('API Endpoint must have a valid domain name.'))
            
            # Ensure path is present (at least /)
            if not parsed.path:
                raise ValidationError(_('API Endpoint must have a valid path.'))
                
        except ValidationError:
            # Re-raise ValidationError as-is
            raise
        except Exception as e:
            _logger.error(f'Error validating endpoint URL: {str(e)}')
            raise ValidationError(_('API Endpoint URL format is invalid: %s') % str(e))

    def _trigger_environment_switch_wizard(self, old_environment, new_environment):
        """
        Trigger the environment switch confirmation wizard.
        
        This method is called when the user attempts to change the environment
        setting. It creates a wizard instance with the current and target
        environments and returns an action to display the wizard.
        
        Args:
            old_environment (str): Current environment ('test' or 'production')
            new_environment (str): Target environment ('test' or 'production')
            
        Returns:
            dict: Action to open the environment switch wizard
            
        Validates Requirements: 9.5
        """
        # Create wizard record with environment information
        wizard = self.env['jofotara.environment.switch'].create({
            'current_environment': old_environment,
            'target_environment': new_environment,
        })
        
        # Return action to open the wizard
        return {
            'name': _('Confirm Environment Switch'),
            'type': 'ir.actions.act_window',
            'res_model': 'jofotara.environment.switch',
            'res_id': wizard.id,
            'view_mode': 'form',
            'target': 'new',
        }
    
    def execute(self):
        """
        Override execute to handle environment changes with confirmation.
        
        This method is called when the user clicks Save in the settings.
        It checks if the environment is being changed and triggers the
        confirmation wizard if needed.
        
        Returns:
            dict: Action result (wizard or standard save)
            
        Validates Requirements: 9.5
        """
        # Get the old environment before any changes
        old_environment = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.environment', 'test'
        )
        
        # Check if environment is being changed
        if self.jofotara_enabled and self.jofotara_environment != old_environment:
            # Store all settings in context for later application
            self.env.context = dict(self.env.context, 
                pending_settings={
                    'jofotara_enabled': self.jofotara_enabled,
                    'jofotara_api_token': self.jofotara_api_token,
                    'jofotara_api_endpoint': self.jofotara_api_endpoint,
                    'jofotara_environment': self.jofotara_environment,
                    'jofotara_company_tax_id': self.jofotara_company_tax_id,
                }
            )
            # Trigger the wizard
            return self._trigger_environment_switch_wizard(old_environment, self.jofotara_environment)
        
        # No environment change, proceed with normal save
        return super(ResConfigSettings, self).execute()


    
    def test_jofotara_connection(self):
        """
        Test connection to JoFatora API.
        
        This method:
        1. Validates that required configuration fields are present
        2. Gets the appropriate API endpoint based on environment setting
        3. Validates the API endpoint URL
        4. Creates an API client instance
        5. Calls the authenticate() method
        6. Updates the connection status field
        7. Displays success or error message to the user
        
        Returns:
            dict: Action to display result message
            
        Validates Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 9.1, 9.2
        """
        self.ensure_one()
        
        # Validate configuration
        if not self.jofotara_client_id:
            raise ValidationError(_('Client ID is required to test connection.'))
        if not self.jofotara_client_secret:
            raise ValidationError(_('Secret Key is required to test connection.'))
        if not self.jofotara_company_tax_id:
            raise ValidationError(_('Company Tax ID is required to test connection.'))
        
        # Get the appropriate endpoint based on environment setting
        api_endpoint = self.get_current_api_endpoint()
        
        # Validate endpoint URL
        try:
            self._validate_endpoint(api_endpoint)
        except ValidationError as e:
            raise ValidationError(_('Invalid API Endpoint: %s') % str(e))
        
        try:
            # Import the API client
            from odoo.addons.fatora_integration.lib.jofotara_api_client import JoFotaraAPIClient
            
            # Get the decrypted Secret Key for API use
            client_secret = self.jofotara_client_secret.strip()
            
            # Create API client instance with environment-based endpoint
            api_client = JoFotaraAPIClient(
                api_endpoint=api_endpoint,
                client_id=self.jofotara_client_id,
                client_secret=client_secret,
                company_tax_id=self.jofotara_company_tax_id
            )
            
            # Call authenticate() method
            _logger.info(f'Testing connection to JoFatora API at {api_endpoint}...')
            result = api_client.authenticate()
            
            # Update connection status based on result
            if result.get('success'):
                # Success - update status to Connected
                connection_status = 'Connected'
                self.env['ir.config_parameter'].sudo().set_param(
                    'fatora_integration.last_connection_test',
                    connection_status
                )
                
                _logger.info('JoFatora connection test successful')
                
                # Display success message to user
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': _('Connection Successful'),
                        'message': result.get('message', _('Successfully connected to JoFatora API')),
                        'type': 'success',
                        'sticky': False,
                    }
                }
            else:
                # Failure - update status to Error
                error_message = result.get('message', 'Connection failed')
                connection_status = f'Error: {error_message}'
                self.env['ir.config_parameter'].sudo().set_param(
                    'fatora_integration.last_connection_test',
                    connection_status
                )
                
                _logger.warning(f'JoFatora connection test failed: {error_message}')
                
                # Display error message to user with failure details
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': _('Connection Failed'),
                        'message': error_message,
                        'type': 'danger',
                        'sticky': True,
                    }
                }
                
        except Exception as e:
            # Handle unexpected errors
            error_msg = str(e)
            connection_status = f'Error: {error_msg}'
            self.env['ir.config_parameter'].sudo().set_param(
                'fatora_integration.last_connection_test',
                connection_status
            )
            
            _logger.error(f'JoFatora connection test error: {error_msg}', exc_info=True)
            
            # Display error message to user
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Connection Test Error'),
                    'message': _('An error occurred while testing the connection: %s') % error_msg,
                    'type': 'danger',
                    'sticky': True,
                }
            }


