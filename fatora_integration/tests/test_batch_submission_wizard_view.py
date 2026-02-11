# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.tests import tagged, TransactionCase
from odoo.exceptions import UserError


@tagged('post_install', '-at_install', 'jofotara')
class TestBatchSubmissionWizardView(TransactionCase):
    """
    Test cases for the JoFotara batch submission wizard view.
    
    Validates Requirements: 12.3, 12.4
    Task: 15.2 - Create batch submission wizard view
    """
    
    def setUp(self):
        super(TestBatchSubmissionWizardView, self).setUp()
        
        # Create test partner
        self.partner = self.env['res.partner'].create({
            'name': 'Test Customer',
            'vat': '1234567890',
            'street': 'Test Street',
            'city': 'Amman',
            'country_id': self.env.ref('base.jo').id,
        })
        
        # Create test product
        self.product = self.env['product.product'].create({
            'name': 'Test Product',
            'type': 'service',
            'list_price': 100.0,
        })
        
        # Create test tax (16% Jordan VAT)
        self.tax = self.env['account.tax'].create({
            'name': 'Jordan VAT 16%',
            'amount': 16.0,
            'amount_type': 'percent',
            'type_tax_use': 'sale',
        })
        
        # Create test invoices
        self.invoices = self.env['account.move']
        for i in range(3):
            invoice = self.env['account.move'].create({
                'move_type': 'out_invoice',
                'partner_id': self.partner.id,
                'invoice_date': '2025-01-15',
                'invoice_line_ids': [(0, 0, {
                    'product_id': self.product.id,
                    'quantity': 1,
                    'price_unit': 100.0,
                    'tax_ids': [(6, 0, [self.tax.id])],
                })],
            })
            self.invoices |= invoice
        
        # Post the invoices
        self.invoices.action_post()
    
    def test_wizard_view_exists(self):
        """Test that the batch submission wizard view is defined"""
        view = self.env.ref('fatora_integration.view_jofotara_batch_submit_form', raise_if_not_found=False)
        self.assertIsNotNone(view, "Batch submission wizard form view should exist")
        self.assertEqual(view.model, 'jofotara.batch.submit', "View should be for jofotara.batch.submit model")
    
    def test_wizard_action_exists(self):
        """Test that the batch submission wizard action is defined"""
        action = self.env.ref('fatora_integration.action_jofotara_batch_submit', raise_if_not_found=False)
        self.assertIsNotNone(action, "Batch submission wizard action should exist")
        self.assertEqual(action.res_model, 'jofotara.batch.submit', "Action should open jofotara.batch.submit wizard")
        self.assertEqual(action.target, 'new', "Action should open in a dialog")
    
    def test_wizard_creation_with_invoices(self):
        """Test wizard creation with selected invoices from context"""
        wizard = self.env['jofotara.batch.submit'].with_context(
            active_ids=self.invoices.ids,
            active_model='account.move'
        ).create({})
        
        self.assertEqual(len(wizard.invoice_ids), 3, "Wizard should have 3 invoices")
        self.assertEqual(wizard.total_count, 3, "Total count should be 3")
        self.assertEqual(wizard.state, 'draft', "Initial state should be draft")
        self.assertEqual(wizard.processed_count, 0, "Processed count should be 0")
        self.assertEqual(wizard.success_count, 0, "Success count should be 0")
        self.assertEqual(wizard.failed_count, 0, "Failed count should be 0")
        self.assertEqual(wizard.skipped_count, 0, "Skipped count should be 0")
    
    def test_wizard_progress_fields_visible(self):
        """Test that progress tracking fields are present in the wizard"""
        wizard = self.env['jofotara.batch.submit'].with_context(
            active_ids=self.invoices.ids,
            active_model='account.move'
        ).create({})
        
        # Check that all progress tracking fields exist
        self.assertTrue(hasattr(wizard, 'progress_percentage'), "Wizard should have progress_percentage field")
        self.assertTrue(hasattr(wizard, 'current_invoice_id'), "Wizard should have current_invoice_id field")
        self.assertTrue(hasattr(wizard, 'success_count'), "Wizard should have success_count field")
        self.assertTrue(hasattr(wizard, 'failed_count'), "Wizard should have failed_count field")
        self.assertTrue(hasattr(wizard, 'skipped_count'), "Wizard should have skipped_count field")
        self.assertTrue(hasattr(wizard, 'error_log'), "Wizard should have error_log field")
        self.assertTrue(hasattr(wizard, 'summary_message'), "Wizard should have summary_message field")
    
    def test_wizard_progress_percentage_computation(self):
        """Test that progress percentage is computed correctly"""
        wizard = self.env['jofotara.batch.submit'].with_context(
            active_ids=self.invoices.ids,
            active_model='account.move'
        ).create({})
        
        # Initial progress should be 0%
        self.assertEqual(wizard.progress_percentage, 0.0, "Initial progress should be 0%")
        
        # Update processed count
        wizard.write({
            'processed_count': 1,
            'total_count': 3
        })
        
        # Progress should be 33.33%
        self.assertAlmostEqual(wizard.progress_percentage, 33.33, places=1, 
                              msg="Progress should be approximately 33.33% after processing 1 of 3")
        
        # Update to 2 processed
        wizard.write({
            'processed_count': 2
        })
        
        # Progress should be 66.67%
        self.assertAlmostEqual(wizard.progress_percentage, 66.67, places=1,
                              msg="Progress should be approximately 66.67% after processing 2 of 3")
        
        # Update to all processed
        wizard.write({
            'processed_count': 3
        })
        
        # Progress should be 100%
        self.assertEqual(wizard.progress_percentage, 100.0, "Progress should be 100% after processing all")
    
    def test_wizard_state_transitions(self):
        """Test that wizard state transitions work correctly"""
        wizard = self.env['jofotara.batch.submit'].with_context(
            active_ids=self.invoices.ids,
            active_model='account.move'
        ).create({})
        
        # Initial state should be draft
        self.assertEqual(wizard.state, 'draft', "Initial state should be draft")
        
        # Transition to in_progress
        wizard.write({'state': 'in_progress'})
        self.assertEqual(wizard.state, 'in_progress', "State should transition to in_progress")
        
        # Transition to done
        wizard.write({'state': 'done'})
        self.assertEqual(wizard.state, 'done', "State should transition to done")
    
    def test_wizard_summary_generation(self):
        """Test that summary message is generated correctly"""
        wizard = self.env['jofotara.batch.submit'].with_context(
            active_ids=self.invoices.ids,
            active_model='account.move'
        ).create({})
        
        # Simulate completed batch
        wizard.write({
            'state': 'done',
            'total_count': 3,
            'processed_count': 3,
            'success_count': 2,
            'failed_count': 1,
            'skipped_count': 0
        })
        
        # Generate summary
        summary = wizard._generate_summary(['Invoice INV/001: Network error'])
        
        # Check summary contains key information
        self.assertIn('Batch Submission Completed', summary, "Summary should contain title")
        self.assertIn('Total invoices: 3', summary, "Summary should contain total count")
        self.assertIn('Successfully submitted: 2', summary, "Summary should contain success count")
        self.assertIn('Failed: 1', summary, "Summary should contain failed count")
        self.assertIn('Success Rate:', summary, "Summary should contain success rate")
    
    def test_wizard_error_log_display(self):
        """Test that error log is displayed when there are failures"""
        wizard = self.env['jofotara.batch.submit'].with_context(
            active_ids=self.invoices.ids,
            active_model='account.move'
        ).create({})
        
        # Simulate batch with errors
        error_messages = [
            'Invoice INV/001: Network timeout',
            'Invoice INV/002: Invalid tax rate'
        ]
        
        wizard.write({
            'state': 'done',
            'failed_count': 2,
            'error_log': '\n'.join(error_messages)
        })
        
        # Check error log is populated
        self.assertIn('Invoice INV/001: Network timeout', wizard.error_log, 
                     "Error log should contain first error")
        self.assertIn('Invoice INV/002: Invalid tax rate', wizard.error_log,
                     "Error log should contain second error")
    
    def test_wizard_close_action(self):
        """Test that close action works correctly"""
        wizard = self.env['jofotara.batch.submit'].with_context(
            active_ids=self.invoices.ids,
            active_model='account.move'
        ).create({})
        
        # Call close action
        result = wizard.action_close()
        
        # Check result is a close action
        self.assertEqual(result.get('type'), 'ir.actions.act_window_close',
                        "Close action should return window close action")
    
    def test_wizard_view_has_progress_bar(self):
        """Test that the view includes a progress bar widget"""
        view = self.env.ref('fatora_integration.view_jofotara_batch_submit_form')
        view_arch = view.arch
        
        # Check for progress bar widget
        self.assertIn('widget="progressbar"', view_arch,
                     "View should include progressbar widget for progress_percentage field")
    
    def test_wizard_view_has_state_dependent_visibility(self):
        """Test that view elements have state-dependent visibility"""
        view = self.env.ref('fatora_integration.view_jofotara_batch_submit_form')
        view_arch = view.arch
        
        # Check for state-dependent visibility attributes
        self.assertIn('invisible="state != \'draft\'"', view_arch,
                     "View should have draft-specific sections")
        self.assertIn('invisible="state != \'in_progress\'"', view_arch,
                     "View should have in_progress-specific sections")
        self.assertIn('invisible="state != \'done\'"', view_arch,
                     "View should have done-specific sections")
    
    def test_wizard_view_has_summary_notebook(self):
        """Test that the view includes a notebook with summary and error log tabs"""
        view = self.env.ref('fatora_integration.view_jofotara_batch_submit_form')
        view_arch = view.arch
        
        # Check for notebook with summary and error log pages
        self.assertIn('<notebook>', view_arch, "View should include a notebook")
        self.assertIn('string="Summary"', view_arch, "View should have Summary tab")
        self.assertIn('string="Error Log"', view_arch, "View should have Error Log tab")
    
    def test_wizard_view_has_status_bar(self):
        """Test that the view includes a status bar for state field"""
        view = self.env.ref('fatora_integration.view_jofotara_batch_submit_form')
        view_arch = view.arch
        
        # Check for statusbar widget
        self.assertIn('widget="statusbar"', view_arch,
                     "View should include statusbar widget for state field")
        self.assertIn('statusbar_visible="draft,in_progress,done"', view_arch,
                     "Statusbar should show draft, in_progress, and done states")
