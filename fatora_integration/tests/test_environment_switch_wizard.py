# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.tests import tagged, TransactionCase
from odoo.exceptions import UserError


@tagged('post_install', '-at_install', 'jofotara')
class TestEnvironmentSwitchWizard(TransactionCase):
    """
    Test cases for the JoFatora environment switch confirmation wizard.
    
    These tests verify that:
    - The wizard is triggered when environment changes
    - Appropriate warnings are displayed for production switches
    - Environment changes are applied after confirmation
    - Cancellation prevents environment changes
    
    Validates Requirements: 9.5
    """
    
    def setUp(self):
        super(TestEnvironmentSwitchWizard, self).setUp()
        
        # Set up initial configuration in test mode
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.environment', 'test'
        )
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.enabled', True
        )
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.api_token', 'test_token_123'
        )
        self.env['ir.config_parameter'].sudo().set_param(
            'fatora_integration.company_tax_id', '1234567890'
        )
    
    def test_wizard_creation_test_to_production(self):
        """Test that wizard is created with correct values when switching to production."""
        wizard = self.env['jofotara.environment.switch'].create({
            'current_environment': 'test',
            'target_environment': 'production',
        })
        
        self.assertEqual(wizard.current_environment, 'test')
        self.assertEqual(wizard.target_environment, 'production')
        self.assertIn('PRODUCTION', wizard.warning_message)
        self.assertIn('Warning', wizard.warning_message)
    
    def test_wizard_creation_production_to_test(self):
        """Test that wizard is created with correct values when switching to test."""
        wizard = self.env['jofotara.environment.switch'].create({
            'current_environment': 'production',
            'target_environment': 'test',
        })
        
        self.assertEqual(wizard.current_environment, 'production')
        self.assertEqual(wizard.target_environment, 'test')
        self.assertIn('TEST', wizard.warning_message)
    
    def test_warning_message_for_production_switch(self):
        """Test that production switch displays strong warning."""
        wizard = self.env['jofotara.environment.switch'].create({
            'current_environment': 'test',
            'target_environment': 'production',
        })
        
        warning = wizard.warning_message
        
        # Check for key warning elements
        self.assertIn('PRODUCTION', warning)
        self.assertIn('ISTD', warning)
        self.assertIn('tax', warning.lower())
        self.assertIn('official', warning.lower())
        self.assertIn('cannot undo', warning.lower())
    
    def test_warning_message_for_test_switch(self):
        """Test that test switch displays informational message."""
        wizard = self.env['jofotara.environment.switch'].create({
            'current_environment': 'production',
            'target_environment': 'test',
        })
        
        warning = wizard.warning_message
        
        # Check for key informational elements
        self.assertIn('TEST', warning)
        self.assertIn('test server', warning.lower())
        self.assertIn('NOT be reported', warning)
        self.assertIn('testing purposes', warning.lower())
    
    def test_confirm_switch_updates_environment(self):
        """Test that confirming the switch updates the environment configuration."""
        # Create wizard for test to production switch
        wizard = self.env['jofotara.environment.switch'].create({
            'current_environment': 'test',
            'target_environment': 'production',
        })
        
        # Confirm the switch
        result = wizard.action_confirm_switch()
        
        # Verify environment was updated
        new_environment = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.environment'
        )
        self.assertEqual(new_environment, 'production')
        
        # Verify notification is returned
        self.assertEqual(result['type'], 'ir.actions.client')
        self.assertEqual(result['tag'], 'display_notification')
        self.assertIn('success', result['params']['type'])
    
    def test_confirm_switch_updates_endpoint(self):
        """Test that confirming the switch updates the API endpoint."""
        # Create wizard for test to production switch
        wizard = self.env['jofotara.environment.switch'].create({
            'current_environment': 'test',
            'target_environment': 'production',
        })
        
        # Confirm the switch
        wizard.action_confirm_switch()
        
        # Verify endpoint was updated to production
        new_endpoint = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.api_endpoint'
        )
        
        # Should contain production URL
        self.assertIn('jofotara.gov.jo', new_endpoint)
        self.assertNotIn('test', new_endpoint)
    
    def test_cancel_does_not_update_environment(self):
        """Test that cancelling the wizard does not change the environment."""
        # Store original environment
        original_environment = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.environment'
        )
        
        # Create wizard
        wizard = self.env['jofotara.environment.switch'].create({
            'current_environment': 'test',
            'target_environment': 'production',
        })
        
        # Cancel the switch
        result = wizard.action_cancel()
        
        # Verify environment was NOT updated
        current_environment = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.environment'
        )
        self.assertEqual(current_environment, original_environment)
        
        # Verify window close action is returned
        self.assertEqual(result['type'], 'ir.actions.act_window_close')
    
    def test_wizard_requires_target_environment(self):
        """Test that wizard validation requires target environment."""
        # Create wizard without target environment
        wizard = self.env['jofotara.environment.switch'].create({
            'current_environment': 'test',
            'target_environment': False,
        })
        
        # Attempting to confirm should raise error
        with self.assertRaises(UserError):
            wizard.action_confirm_switch()
    
    def test_multiple_environment_switches(self):
        """Test that multiple environment switches work correctly."""
        # First switch: test to production
        wizard1 = self.env['jofotara.environment.switch'].create({
            'current_environment': 'test',
            'target_environment': 'production',
        })
        wizard1.action_confirm_switch()
        
        env_after_first = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.environment'
        )
        self.assertEqual(env_after_first, 'production')
        
        # Second switch: production back to test
        wizard2 = self.env['jofotara.environment.switch'].create({
            'current_environment': 'production',
            'target_environment': 'test',
        })
        wizard2.action_confirm_switch()
        
        env_after_second = self.env['ir.config_parameter'].sudo().get_param(
            'fatora_integration.environment'
        )
        self.assertEqual(env_after_second, 'test')
