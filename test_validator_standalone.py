#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Standalone test runner for JoFotaraValidator.
Runs tests without requiring full Odoo installation.
"""

import sys
import os

# Add the module directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import the validator directly without triggering module __init__
import importlib.util
spec = importlib.util.spec_from_file_location(
    "jofotara_validator",
    os.path.join(os.path.dirname(__file__), "l10n_jo_edi_jofotara", "lib", "jofotara_validator.py")
)
validator_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator_module)
JoFotaraValidator = validator_module.JoFotaraValidator

# Import test framework
import unittest
from unittest.mock import Mock

class TestJoFotaraValidator(unittest.TestCase):
    """Test cases for JoFotaraValidator"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.validator = JoFotaraValidator()
    
    def _create_mock_invoice(self, **kwargs):
        """Create a mock invoice with default valid values."""
        defaults = {
            'name': 'INV/2025/0001',
            'invoice_date': '2025-01-15',
            'partner_id': Mock(
                name='Test Customer',
                vat=None,
                street=None,
                city=None,
                country_id=None
            ),
            'invoice_line_ids': [
                Mock(
                    price_subtotal=100.0,
                    price_total=116.0,
                    tax_ids=[Mock(amount=16.0)]
                )
            ],
            'amount_untaxed': 100.0,
            'amount_tax': 16.0,
            'amount_total': 116.0
        }
        defaults.update(kwargs)
        return Mock(**defaults)
    
    # Core validation tests
    
    def test_validate_invoice_valid(self):
        """Test validation of a valid invoice"""
        invoice = self._create_mock_invoice()
        result = self.validator.validate_invoice(invoice)
        self.assertTrue(result['valid'])
        self.assertEqual(len(result['errors']), 0)
        print("✓ Valid invoice passes validation")
    
    def test_validate_invoice_multiple_errors(self):
        """Test validation collects multiple errors"""
        invoice = self._create_mock_invoice(
            name=None,
            invoice_line_ids=[
                Mock(
                    price_subtotal=100.0,
                    price_total=115.0,
                    tax_ids=[Mock(amount=15.0)]
                )
            ]
        )
        result = self.validator.validate_invoice(invoice)
        self.assertFalse(result['valid'])
        self.assertGreater(len(result['errors']), 1)
        print(f"✓ Multiple errors detected: {len(result['errors'])} errors")
    
    # Required fields tests
    
    def test_check_required_fields_all_present(self):
        """Test when all required fields are present"""
        invoice = self._create_mock_invoice()
        missing = self.validator._check_required_fields(invoice)
        self.assertEqual(len(missing), 0)
        print("✓ All required fields present")
    
    def test_check_required_fields_missing_name(self):
        """Test detection of missing invoice number"""
        invoice = self._create_mock_invoice(name=None)
        missing = self.validator._check_required_fields(invoice)
        self.assertIn('Invoice number', missing)
        print("✓ Missing invoice number detected")
    
    def test_check_required_fields_empty_lines(self):
        """Test detection of empty invoice lines"""
        invoice = self._create_mock_invoice(invoice_line_ids=[])
        missing = self.validator._check_required_fields(invoice)
        self.assertIn('Invoice lines', missing)
        print("✓ Empty invoice lines detected")
    
    # Tax rate validation tests
    
    def test_validate_tax_rates_all_valid_rates(self):
        """Test all valid Jordan tax rates (0%, 4%, 10%, 16%)"""
        for rate in [0.0, 4.0, 10.0, 16.0]:
            invoice = self._create_mock_invoice(
                invoice_line_ids=[
                    Mock(
                        price_subtotal=100.0,
                        price_total=100.0 + rate,
                        tax_ids=[Mock(amount=rate)]
                    )
                ]
            )
            errors = self.validator._validate_tax_rates(invoice)
            self.assertEqual(len(errors), 0)
        print("✓ All valid tax rates (0%, 4%, 10%, 16%) accepted")
    
    def test_validate_tax_rates_invalid_15_percent(self):
        """Test rejection of invalid 15% tax rate"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(
                    price_subtotal=100.0,
                    price_total=115.0,
                    tax_ids=[Mock(amount=15.0)]
                )
            ]
        )
        errors = self.validator._validate_tax_rates(invoice)
        self.assertEqual(len(errors), 1)
        self.assertIn('15.0%', errors[0])
        print("✓ Invalid 15% tax rate rejected")
    
    def test_validate_tax_rates_no_taxes(self):
        """Test validation of line without taxes (0% implicit)"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(
                    price_subtotal=100.0,
                    price_total=100.0,
                    tax_ids=[]
                )
            ]
        )
        errors = self.validator._validate_tax_rates(invoice)
        self.assertEqual(len(errors), 0)
        print("✓ Lines without taxes accepted (0% implicit)")
    
    # Total validation tests
    
    def test_validate_totals_correct(self):
        """Test validation of correct invoice totals"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(price_subtotal=100.0, price_total=116.0)
            ],
            amount_untaxed=100.0,
            amount_tax=16.0,
            amount_total=116.0
        )
        errors = self.validator._validate_totals(invoice)
        self.assertEqual(len(errors), 0)
        print("✓ Correct invoice totals validated")
    
    def test_validate_totals_tax_mismatch(self):
        """Test detection of tax amount mismatch"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(price_subtotal=100.0, price_total=116.0)
            ],
            amount_untaxed=100.0,
            amount_tax=15.0,
            amount_total=115.0
        )
        errors = self.validator._validate_totals(invoice)
        self.assertGreater(len(errors), 0)
        self.assertTrue(any('tax amount mismatch' in e for e in errors))
        print("✓ Tax amount mismatch detected")
    
    def test_validate_totals_rounding_tolerance(self):
        """Test that small rounding differences are tolerated"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(price_subtotal=100.0, price_total=116.0)
            ],
            amount_untaxed=100.005,
            amount_tax=16.005,
            amount_total=116.005
        )
        errors = self.validator._validate_totals(invoice)
        self.assertEqual(len(errors), 0)
        print("✓ Rounding tolerance (0.01) working correctly")
    
    # Partner info validation tests
    
    def test_validate_partner_info_b2c_valid(self):
        """Test validation of B2C transaction (no VAT)"""
        invoice = self._create_mock_invoice(
            partner_id=Mock(
                name='John Doe',
                vat=None,
                street=None,
                city=None,
                country_id=None
            )
        )
        errors = self.validator._validate_partner_info(invoice)
        self.assertEqual(len(errors), 0)
        print("✓ B2C transaction (no VAT) validated")
    
    def test_validate_partner_info_b2b_valid(self):
        """Test validation of valid B2B transaction"""
        invoice = self._create_mock_invoice(
            partner_id=Mock(
                name='ABC Company',
                vat='1234567890',
                street='123 Main St',
                city='Amman',
                country_id=Mock(name='Jordan')
            )
        )
        errors = self.validator._validate_partner_info(invoice)
        self.assertEqual(len(errors), 0)
        print("✓ B2B transaction with complete info validated")
    
    def test_validate_partner_info_b2b_missing_address(self):
        """Test detection of missing address in B2B"""
        invoice = self._create_mock_invoice(
            partner_id=Mock(
                name='ABC Company',
                vat='1234567890',
                street=None,
                city='Amman',
                country_id=Mock(name='Jordan')
            )
        )
        errors = self.validator._validate_partner_info(invoice)
        self.assertEqual(len(errors), 1)
        self.assertIn('address is required', errors[0])
        print("✓ Missing address in B2B transaction detected")
    
    def test_validate_partner_info_b2b_multiple_missing(self):
        """Test detection of multiple missing fields in B2B"""
        invoice = self._create_mock_invoice(
            partner_id=Mock(
                name='ABC Company',
                vat='1234567890',
                street=None,
                city=None,
                country_id=None
            )
        )
        errors = self.validator._validate_partner_info(invoice)
        self.assertEqual(len(errors), 3)
        print(f"✓ Multiple missing B2B fields detected: {len(errors)} errors")


if __name__ == '__main__':
    print("\n" + "="*70)
    print("JoFotara Validator Test Suite")
    print("="*70 + "\n")
    
    # Run tests with verbose output
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestJoFotaraValidator)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print("Test Summary")
    print("="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("="*70 + "\n")
    
    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)
