# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.tests import tagged, TransactionCase
from odoo.exceptions import ValidationError
import base64
from unittest.mock import patch, MagicMock


@tagged('post_install', '-at_install', 'jofotara')
class TestResConfigSettings(TransactionCase):
    """Test cases for JoFotara configuration settings."""
    
    def setUp(self):
        super(TestResConfigSettings, self).setUp()
        self.config_settings = self.env['res.config.settings']
        
    def test_01_fields_exist(self):
        """Test that all required fields exist in the model."""
        settings = self.config_settings.create({})
        
        # Check that all fields exist
        self.assertTrue(hasattr(settings, 'jofotara_enabled'))
        self.assertTrue(hasattr(settings, 'jofotara_api_token'))
        self.assertTrue(hasattr(settings, 'jofotara_api_endpoint'))
        self.assertTrue(hasattr(settings, 'jofotara_environment'))
        self.assertTrue(hasattr(settings, 'jofotara_company_tax_id'))
        self.assertTrue(hasattr(settings, 'jofotara_connection_status'))
    
    def test_02_default_values(self):
        """Test that default values are set correctly."""
        settings = self.config_settings.create({})
        
        # Default environment should be 'test'
        self.assertEqual(settings.jofotara_environment, 'test')
        
        # Connection status should be computed
        self.assertIn(settings.jofotara_connection_status, ['Disabled', 'Not Configured', 'Unknown'])
    
    def test_03_token_encryption(self):
        """Test that tokens are encrypted when saved."""
        test_token = 'my_secret_bearer_token_12345'
        
        settings = self.config_settings.create({
            'jofotara_enabled': True,
            'jofotara_api_token': test_token,
            'jofotara_company_tax_id': '1234567890',
            'jofotara_environment': 'test',
        })
        
        # Save settings
        settings.execute()
        
        # Get stored token from config parameters
        stored_token = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.api_token'
        )
        
        # Stored token should be encrypted (not equal to plain text)
        self.assertNotEqual(stored_token, test_token)
        self.assertTrue(len(stored_token) > 0)
        
        # Verify it's base64 encoded
        try:
            decoded = base64.b64decode(stored_token.encode('utf-8')).decode('utf-8')
            self.assertEqual(decoded, test_token)
        except Exception:
            self.fail("Stored token is not valid base64")
    
    def test_04_token_decryption(self):
        """Test that tokens are decrypted when loaded."""
        test_token = 'another_secret_token_67890'
        
        # Manually encrypt and store token
        settings = self.config_settings.create({})
        encrypted = settings._encrypt_token(test_token)
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.api_token',
            encrypted
        )
        
        # Load settings
        new_settings = self.config_settings.create({})
        values = new_settings.get_values()
        
        # Token should be decrypted
        self.assertEqual(values.get('jofotara_api_token'), test_token)
    
    def test_05_validation_enabled_without_token(self):
        """Test that validation fails when enabled without token."""
        settings = self.config_settings.create({
            'jofotara_enabled': True,
            'jofotara_company_tax_id': '1234567890',
        })
        
        # Should raise ValidationError
        with self.assertRaises(ValidationError) as context:
            settings.execute()
        
        self.assertIn('Bearer Token', str(context.exception))
    
    def test_06_validation_enabled_without_tax_id(self):
        """Test that validation fails when enabled without tax ID."""
        settings = self.config_settings.create({
            'jofotara_enabled': True,
            'jofotara_api_token': 'test_token',
        })
        
        # Should raise ValidationError
        with self.assertRaises(ValidationError) as context:
            settings.execute()
        
        self.assertIn('Tax ID', str(context.exception))
    
    def test_07_get_api_endpoint_test(self):
        """Test that get_api_endpoint returns test endpoint."""
        settings = self.config_settings.create({})
        
        endpoint = settings.get_api_endpoint('test')
        
        self.assertEqual(endpoint, settings.JOFOTARA_TEST_ENDPOINT)
        self.assertIn('test', endpoint.lower())
    
    def test_08_get_api_endpoint_production(self):
        """Test that get_api_endpoint returns production endpoint."""
        settings = self.config_settings.create({})
        
        endpoint = settings.get_api_endpoint('production')
        
        self.assertEqual(endpoint, settings.JOFOTARA_PRODUCTION_ENDPOINT)
        self.assertNotIn('test', endpoint.lower())
    
    def test_09_get_api_endpoint_default(self):
        """Test that get_api_endpoint uses current environment when not specified."""
        # Set environment to production
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.environment',
            'production'
        )
        
        settings = self.config_settings.create({})
        endpoint = settings.get_api_endpoint()
        
        self.assertEqual(endpoint, settings.JOFOTARA_PRODUCTION_ENDPOINT)
    
    def test_10_connection_status_disabled(self):
        """Test connection status when integration is disabled."""
        settings = self.config_settings.create({
            'jofotara_enabled': False,
        })
        
        self.assertEqual(settings.jofotara_connection_status, 'Disabled')
    
    def test_11_connection_status_not_configured(self):
        """Test connection status when not fully configured."""
        settings = self.config_settings.create({
            'jofotara_enabled': True,
        })
        
        self.assertEqual(settings.jofotara_connection_status, 'Not Configured')
    
    def test_12_test_connection_without_token(self):
        """Test that connection test fails without token."""
        settings = self.config_settings.create({
            'jofotara_company_tax_id': '1234567890',
            'jofotara_api_endpoint': 'https://test.example.com',
        })
        
        with self.assertRaises(ValidationError) as context:
            settings.test_jofotara_connection()
        
        self.assertIn('Bearer Token', str(context.exception))
    
    def test_13_test_connection_without_tax_id(self):
        """Test that connection test fails without tax ID."""
        settings = self.config_settings.create({
            'jofotara_api_token': 'test_token',
            'jofotara_api_endpoint': 'https://test.example.com',
        })
        
        with self.assertRaises(ValidationError) as context:
            settings.test_jofotara_connection()
        
        self.assertIn('Tax ID', str(context.exception))
    
    def test_14_test_connection_without_endpoint(self):
        """Test that connection test fails without endpoint."""
        settings = self.config_settings.create({
            'jofotara_api_token': 'test_token',
            'jofotara_company_tax_id': '1234567890',
        })
        
        with self.assertRaises(ValidationError) as context:
            settings.test_jofotara_connection()
        
        self.assertIn('Endpoint', str(context.exception))
    
    def test_15_test_connection_with_valid_config(self):
        """Test that connection test succeeds with valid configuration."""
        settings = self.config_settings.create({
            'jofotara_api_token': 'test_token',
            'jofotara_company_tax_id': '1234567890',
            'jofotara_api_endpoint': 'https://test.example.com',
        })
        
        # Should not raise an error
        result = settings.test_jofotara_connection()
        
        # Should return a notification action
        self.assertEqual(result.get('type'), 'ir.actions.client')
        self.assertEqual(result.get('tag'), 'display_notification')
    
    def test_16_encrypt_empty_token(self):
        """Test that encrypting empty token returns empty string."""
        settings = self.config_settings.create({})
        
        encrypted = settings._encrypt_token('')
        
        self.assertEqual(encrypted, '')
    
    def test_17_decrypt_empty_token(self):
        """Test that decrypting empty token returns empty string."""
        settings = self.config_settings.create({})
        
        decrypted = settings._decrypt_token('')
        
        self.assertEqual(decrypted, '')
    
    def test_18_default_endpoint_set_on_save(self):
        """Test that default endpoint is set based on environment if not provided."""
        settings = self.config_settings.create({
            'jofotara_enabled': True,
            'jofotara_api_token': 'test_token',
            'jofotara_company_tax_id': '1234567890',
            'jofotara_environment': 'production',
        })
        
        settings.execute()
        
        # Get stored endpoint
        stored_endpoint = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.api_endpoint'
        )
        
        # Should be production endpoint
        self.assertEqual(stored_endpoint, settings.JOFOTARA_PRODUCTION_ENDPOINT)
    
    def test_19_custom_endpoint_preserved(self):
        """Test that custom endpoint is preserved when provided."""
        custom_endpoint = 'https://custom.jofotara.example.com/api'
        
        settings = self.config_settings.create({
            'jofotara_enabled': True,
            'jofotara_api_token': 'test_token',
            'jofotara_company_tax_id': '1234567890',
            'jofotara_api_endpoint': custom_endpoint,
        })
        
        settings.execute()
        
        # Get stored endpoint
        stored_endpoint = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.api_endpoint'
        )
        
        # Should be custom endpoint
        self.assertEqual(stored_endpoint, custom_endpoint)
    
    def test_20_disabled_integration_allows_empty_fields(self):
        """Test that disabled integration doesn't require token or tax ID."""
        settings = self.config_settings.create({
            'jofotara_enabled': False,
        })
        
        # Should not raise ValidationError
        try:
            settings.execute()
        except ValidationError:
            self.fail("Disabled integration should not require token or tax ID")
    
    def test_21_test_connection_invalid_token_format(self):
        """Test that connection test validates token format."""
        settings = self.config_settings.create({
            'jofotara_api_token': 'short',  # Too short
            'jofotara_company_tax_id': '1234567890',
            'jofotara_api_endpoint': 'https://test.example.com',
        })
        
        with self.assertRaises(ValidationError) as context:
            settings.test_jofotara_connection()
        
        self.assertIn('format is invalid', str(context.exception))
    
    @patch('odoo.addons.fatora_integration.lib.jofotara_api_client.JoFotaraAPIClient')
    def test_22_test_connection_success(self, mock_client_class):
        """Test successful connection test updates status and displays success message."""
        # Mock the API client
        mock_client = MagicMock()
        mock_client.authenticate.return_value = {
            'success': True,
            'message': 'Successfully connected to JoFotara API'
        }
        mock_client_class.return_value = mock_client
        
        settings = self.config_settings.create({
            'jofotara_api_token': 'valid_test_token_12345',
            'jofotara_company_tax_id': '1234567890',
            'jofotara_api_endpoint': 'https://test.example.com',
        })
        
        result = settings.test_jofotara_connection()
        
        # Verify API client was called
        mock_client_class.assert_called_once_with(
            api_endpoint='https://test.example.com',
            bearer_token='valid_test_token_12345',
            company_tax_id='1234567890'
        )
        mock_client.authenticate.assert_called_once()
        
        # Verify connection status was updated
        stored_status = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.last_connection_test'
        )
        self.assertEqual(stored_status, 'Connected')
        
        # Verify success notification
        self.assertEqual(result.get('type'), 'ir.actions.client')
        self.assertEqual(result.get('tag'), 'display_notification')
        self.assertEqual(result['params']['type'], 'success')
        self.assertIn('Successful', result['params']['title'])
    
    @patch('odoo.addons.fatora_integration.lib.jofotara_api_client.JoFotaraAPIClient')
    def test_23_test_connection_failure(self, mock_client_class):
        """Test failed connection test updates status and displays error message."""
        # Mock the API client to return failure
        mock_client = MagicMock()
        mock_client.authenticate.return_value = {
            'success': False,
            'message': 'Authentication failed: Invalid token'
        }
        mock_client_class.return_value = mock_client
        
        settings = self.config_settings.create({
            'jofotara_api_token': 'invalid_token_12345',
            'jofotara_company_tax_id': '1234567890',
            'jofotara_api_endpoint': 'https://test.example.com',
        })
        
        result = settings.test_jofotara_connection()
        
        # Verify API client was called
        mock_client.authenticate.assert_called_once()
        
        # Verify connection status was updated with error
        stored_status = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.last_connection_test'
        )
        self.assertIn('Error', stored_status)
        self.assertIn('Invalid token', stored_status)
        
        # Verify error notification
        self.assertEqual(result.get('type'), 'ir.actions.client')
        self.assertEqual(result.get('tag'), 'display_notification')
        self.assertEqual(result['params']['type'], 'danger')
        self.assertIn('Failed', result['params']['title'])
        self.assertIn('Invalid token', result['params']['message'])
    
    @patch('odoo.addons.fatora_integration.lib.jofotara_api_client.JoFotaraAPIClient')
    def test_24_test_connection_exception(self, mock_client_class):
        """Test connection test handles exceptions gracefully."""
        # Mock the API client to raise an exception
        mock_client_class.side_effect = Exception('Network error')
        
        settings = self.config_settings.create({
            'jofotara_api_token': 'valid_token_12345',
            'jofotara_company_tax_id': '1234567890',
            'jofotara_api_endpoint': 'https://test.example.com',
        })
        
        result = settings.test_jofotara_connection()
        
        # Verify connection status was updated with error
        stored_status = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.last_connection_test'
        )
        self.assertIn('Error', stored_status)
        self.assertIn('Network error', stored_status)
        
        # Verify error notification
        self.assertEqual(result.get('type'), 'ir.actions.client')
        self.assertEqual(result.get('tag'), 'display_notification')
        self.assertEqual(result['params']['type'], 'danger')
        self.assertIn('Error', result['params']['title'])
    
    @patch('odoo.addons.fatora_integration.lib.jofotara_api_client.JoFotaraAPIClient')
    def test_25_test_connection_uses_decrypted_token(self, mock_client_class):
        """Test that connection test uses decrypted token."""
        # Mock the API client
        mock_client = MagicMock()
        mock_client.authenticate.return_value = {
            'success': True,
            'message': 'Connected'
        }
        mock_client_class.return_value = mock_client
        
        test_token = 'my_secret_token_12345'
        
        settings = self.config_settings.create({
            'jofotara_api_token': test_token,
            'jofotara_company_tax_id': '1234567890',
            'jofotara_api_endpoint': 'https://test.example.com',
        })
        
        settings.test_jofotara_connection()
        
        # Verify API client was called with the plain text token
        call_args = mock_client_class.call_args
        self.assertEqual(call_args[1]['bearer_token'], test_token)
    
    def test_26_validate_endpoint_empty(self):
        """Test that endpoint validation rejects empty endpoint."""
        settings = self.config_settings.create({})
        
        with self.assertRaises(ValidationError) as context:
            settings._validate_endpoint('')
        
        self.assertIn('cannot be empty', str(context.exception))
    
    def test_27_validate_endpoint_not_https(self):
        """Test that endpoint validation rejects non-HTTPS URLs."""
        settings = self.config_settings.create({})
        
        with self.assertRaises(ValidationError) as context:
            settings._validate_endpoint('http://api.jofotara.gov.jo/v1')
        
        self.assertIn('HTTPS', str(context.exception))
    
    def test_28_validate_endpoint_too_short(self):
        """Test that endpoint validation rejects URLs that are too short."""
        settings = self.config_settings.create({})
        
        with self.assertRaises(ValidationError) as context:
            settings._validate_endpoint('https://')
        
        self.assertIn('too short', str(context.exception))
    
    def test_29_validate_endpoint_with_query_params(self):
        """Test that endpoint validation rejects URLs with query parameters."""
        settings = self.config_settings.create({})
        
        with self.assertRaises(ValidationError) as context:
            settings._validate_endpoint('https://api.jofotara.gov.jo/v1?key=value')
        
        self.assertIn('query parameters', str(context.exception))
    
    def test_30_validate_endpoint_with_fragment(self):
        """Test that endpoint validation rejects URLs with fragments."""
        settings = self.config_settings.create({})
        
        with self.assertRaises(ValidationError) as context:
            settings._validate_endpoint('https://api.jofotara.gov.jo/v1#section')
        
        self.assertIn('fragments', str(context.exception))
    
    def test_31_validate_endpoint_no_domain(self):
        """Test that endpoint validation rejects URLs without domain."""
        settings = self.config_settings.create({})
        
        with self.assertRaises(ValidationError) as context:
            settings._validate_endpoint('https:///path')
        
        self.assertIn('domain', str(context.exception))
    
    def test_32_validate_endpoint_valid(self):
        """Test that endpoint validation accepts valid HTTPS URLs."""
        settings = self.config_settings.create({})
        
        # Should not raise any exception
        try:
            settings._validate_endpoint('https://api.jofotara.gov.jo/v1')
            settings._validate_endpoint('https://api-test.jofotara.gov.jo/v1')
            settings._validate_endpoint('https://custom.example.com/api/v2')
        except ValidationError:
            self.fail("Valid HTTPS URLs should pass validation")
    
    def test_33_set_values_validates_endpoint(self):
        """Test that set_values validates endpoint when provided."""
        settings = self.config_settings.create({
            'jofotara_enabled': True,
            'jofotara_api_token': 'test_token_12345',
            'jofotara_company_tax_id': '1234567890',
            'jofotara_api_endpoint': 'http://insecure.example.com',  # Invalid: not HTTPS
        })
        
        with self.assertRaises(ValidationError) as context:
            settings.execute()
        
        self.assertIn('HTTPS', str(context.exception))
    
    def test_34_test_connection_validates_endpoint(self):
        """Test that test_connection validates endpoint before testing."""
        settings = self.config_settings.create({
            'jofotara_api_token': 'test_token_12345',
            'jofotara_company_tax_id': '1234567890',
            'jofotara_api_endpoint': 'http://insecure.example.com',  # Invalid: not HTTPS
        })
        
        with self.assertRaises(ValidationError) as context:
            settings.test_jofotara_connection()
        
        self.assertIn('HTTPS', str(context.exception))
    
    def test_35_environment_based_endpoint_test(self):
        """Test that endpoint is correctly set based on environment."""
        # Test environment
        settings_test = self.config_settings.create({
            'jofotara_enabled': True,
            'jofotara_api_token': 'test_token_12345',
            'jofotara_company_tax_id': '1234567890',
            'jofotara_environment': 'test',
        })
        settings_test.execute()
        
        endpoint_test = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.api_endpoint'
        )
        self.assertEqual(endpoint_test, settings_test.JOFOTARA_TEST_ENDPOINT)
        
        # Production environment
        settings_prod = self.config_settings.create({
            'jofotara_enabled': True,
            'jofotara_api_token': 'prod_token_12345',
            'jofotara_company_tax_id': '1234567890',
            'jofotara_environment': 'production',
        })
        settings_prod.execute()
        
        endpoint_prod = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.api_endpoint'
        )
        self.assertEqual(endpoint_prod, settings_prod.JOFOTARA_PRODUCTION_ENDPOINT)
