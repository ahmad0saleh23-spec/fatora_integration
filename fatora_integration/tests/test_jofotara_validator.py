# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Unit tests for JoFotaraValidator class.

Tests validation of invoice data before submission to ISTD.
"""

import unittest
from unittest.mock import Mock, MagicMock
from fatora_integration.lib.jofotara_validator import JoFotaraValidator


class TestJoFotaraValidator(unittest.TestCase):
    """Test cases for JoFotaraValidator"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.validator = JoFotaraValidator()
    
    def _create_mock_invoice(self, **kwargs):
        """
        Create a mock invoice with default valid values.
        
        Args:
            **kwargs: Override default values
        """
        # Default valid invoice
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
        
        # Override with provided kwargs
        defaults.update(kwargs)
        
        # Create mock invoice
        invoice = Mock(**defaults)
        
        return invoice
    
    # Tests for validate_invoice()
    
    def test_validate_invoice_valid(self):
        """Test validation of a valid invoice"""
        invoice = self._create_mock_invoice()
        
        result = self.validator.validate_invoice(invoice)
        
        self.assertTrue(result['valid'])
        self.assertEqual(len(result['errors']), 0)
    
    def test_validate_invoice_multiple_errors(self):
        """Test validation collects multiple errors"""
        invoice = self._create_mock_invoice(
            name=None,  # Missing invoice number
            invoice_line_ids=[
                Mock(
                    price_subtotal=100.0,
                    price_total=115.0,  # Invalid tax rate
                    tax_ids=[Mock(amount=15.0)]
                )
            ]
        )
        
        result = self.validator.validate_invoice(invoice)
        
        self.assertFalse(result['valid'])
        self.assertGreater(len(result['errors']), 1)
    
    # Tests for _check_required_fields()
    
    def test_check_required_fields_all_present(self):
        """Test when all required fields are present"""
        invoice = self._create_mock_invoice()
        
        missing = self.validator._check_required_fields(invoice)
        
        self.assertEqual(len(missing), 0)
    
    def test_check_required_fields_missing_name(self):
        """Test detection of missing invoice number"""
        invoice = self._create_mock_invoice(name=None)
        
        missing = self.validator._check_required_fields(invoice)
        
        self.assertIn('Invoice number', missing)
    
    def test_check_required_fields_missing_date(self):
        """Test detection of missing invoice date"""
        invoice = self._create_mock_invoice(invoice_date=None)
        
        missing = self.validator._check_required_fields(invoice)
        
        self.assertIn('Invoice date', missing)
    
    def test_check_required_fields_missing_partner(self):
        """Test detection of missing customer"""
        invoice = self._create_mock_invoice(partner_id=None)
        
        missing = self.validator._check_required_fields(invoice)
        
        self.assertIn('Customer', missing)
    
    def test_check_required_fields_empty_lines(self):
        """Test detection of empty invoice lines"""
        invoice = self._create_mock_invoice(invoice_line_ids=[])
        
        missing = self.validator._check_required_fields(invoice)
        
        self.assertIn('Invoice lines', missing)
    
    def test_check_required_fields_missing_amount_total(self):
        """Test detection of missing total amount"""
        invoice = self._create_mock_invoice(amount_total=None)
        
        missing = self.validator._check_required_fields(invoice)
        
        self.assertIn('Total amount', missing)
    
    def test_check_required_fields_missing_amount_tax(self):
        """Test detection of missing tax amount"""
        invoice = self._create_mock_invoice(amount_tax=None)
        
        missing = self.validator._check_required_fields(invoice)
        
        self.assertIn('Tax amount', missing)
    
    # Tests for _validate_tax_rates()
    
    def test_validate_tax_rates_valid_0_percent(self):
        """Test validation of 0% tax rate"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(
                    price_subtotal=100.0,
                    price_total=100.0,
                    tax_ids=[Mock(amount=0.0)]
                )
            ]
        )
        
        errors = self.validator._validate_tax_rates(invoice)
        
        self.assertEqual(len(errors), 0)
    
    def test_validate_tax_rates_valid_4_percent(self):
        """Test validation of 4% tax rate"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(
                    price_subtotal=100.0,
                    price_total=104.0,
                    tax_ids=[Mock(amount=4.0)]
                )
            ]
        )
        
        errors = self.validator._validate_tax_rates(invoice)
        
        self.assertEqual(len(errors), 0)
    
    def test_validate_tax_rates_valid_10_percent(self):
        """Test validation of 10% tax rate"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(
                    price_subtotal=100.0,
                    price_total=110.0,
                    tax_ids=[Mock(amount=10.0)]
                )
            ]
        )
        
        errors = self.validator._validate_tax_rates(invoice)
        
        self.assertEqual(len(errors), 0)
    
    def test_validate_tax_rates_valid_16_percent(self):
        """Test validation of 16% tax rate"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(
                    price_subtotal=100.0,
                    price_total=116.0,
                    tax_ids=[Mock(amount=16.0)]
                )
            ]
        )
        
        errors = self.validator._validate_tax_rates(invoice)
        
        self.assertEqual(len(errors), 0)
    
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
        self.assertIn('line 1', errors[0])
    
    def test_validate_tax_rates_invalid_20_percent(self):
        """Test rejection of invalid 20% tax rate"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(
                    price_subtotal=100.0,
                    price_total=120.0,
                    tax_ids=[Mock(amount=20.0)]
                )
            ]
        )
        
        errors = self.validator._validate_tax_rates(invoice)
        
        self.assertEqual(len(errors), 1)
        self.assertIn('20.0%', errors[0])
    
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
    
    def test_validate_tax_rates_multiple_lines(self):
        """Test validation of multiple lines with different tax rates"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(
                    price_subtotal=100.0,
                    price_total=116.0,
                    tax_ids=[Mock(amount=16.0)]
                ),
                Mock(
                    price_subtotal=50.0,
                    price_total=52.0,
                    tax_ids=[Mock(amount=4.0)]
                ),
                Mock(
                    price_subtotal=200.0,
                    price_total=200.0,
                    tax_ids=[]
                )
            ]
        )
        
        errors = self.validator._validate_tax_rates(invoice)
        
        self.assertEqual(len(errors), 0)
    
    def test_validate_tax_rates_multiple_invalid(self):
        """Test detection of multiple invalid tax rates"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(
                    price_subtotal=100.0,
                    price_total=115.0,
                    tax_ids=[Mock(amount=15.0)]
                ),
                Mock(
                    price_subtotal=50.0,
                    price_total=60.0,
                    tax_ids=[Mock(amount=20.0)]
                )
            ]
        )
        
        errors = self.validator._validate_tax_rates(invoice)
        
        self.assertEqual(len(errors), 2)
        self.assertIn('line 1', errors[0])
        self.assertIn('line 2', errors[1])
    
    # Tests for _validate_totals()
    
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
    
    def test_validate_totals_subtotal_mismatch(self):
        """Test detection of subtotal mismatch"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(price_subtotal=100.0, price_total=116.0)
            ],
            amount_untaxed=95.0,  # Incorrect
            amount_tax=16.0,
            amount_total=111.0
        )
        
        errors = self.validator._validate_totals(invoice)
        
        self.assertGreater(len(errors), 0)
        self.assertTrue(any('subtotal mismatch' in e for e in errors))
    
    def test_validate_totals_tax_mismatch(self):
        """Test detection of tax amount mismatch"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(price_subtotal=100.0, price_total=116.0)
            ],
            amount_untaxed=100.0,
            amount_tax=15.0,  # Incorrect
            amount_total=115.0
        )
        
        errors = self.validator._validate_totals(invoice)
        
        self.assertGreater(len(errors), 0)
        self.assertTrue(any('tax amount mismatch' in e for e in errors))
    
    def test_validate_totals_total_mismatch(self):
        """Test detection of total amount mismatch"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(price_subtotal=100.0, price_total=116.0)
            ],
            amount_untaxed=100.0,
            amount_tax=16.0,
            amount_total=120.0  # Incorrect
        )
        
        errors = self.validator._validate_totals(invoice)
        
        self.assertGreater(len(errors), 0)
        self.assertTrue(any('total mismatch' in e for e in errors))
    
    def test_validate_totals_multiple_lines(self):
        """Test validation of totals with multiple lines"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(price_subtotal=100.0, price_total=116.0),
                Mock(price_subtotal=50.0, price_total=52.0),
                Mock(price_subtotal=200.0, price_total=200.0)
            ],
            amount_untaxed=350.0,
            amount_tax=18.0,
            amount_total=368.0
        )
        
        errors = self.validator._validate_totals(invoice)
        
        self.assertEqual(len(errors), 0)
    
    def test_validate_totals_rounding_tolerance(self):
        """Test that small rounding differences are tolerated"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[
                Mock(price_subtotal=100.0, price_total=116.0)
            ],
            amount_untaxed=100.005,  # Within tolerance
            amount_tax=16.005,  # Within tolerance
            amount_total=116.005  # Within tolerance
        )
        
        errors = self.validator._validate_totals(invoice)
        
        self.assertEqual(len(errors), 0)
    
    def test_validate_totals_no_lines(self):
        """Test validation with no invoice lines"""
        invoice = self._create_mock_invoice(
            invoice_line_ids=[],
            amount_untaxed=0.0,
            amount_tax=0.0,
            amount_total=0.0
        )
        
        errors = self.validator._validate_totals(invoice)
        
        self.assertEqual(len(errors), 0)
    
    # Tests for _validate_partner_info()
    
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
    
    def test_validate_partner_info_b2c_no_name(self):
        """Test detection of missing customer name in B2C"""
        invoice = self._create_mock_invoice(
            partner_id=Mock(
                name='',
                vat=None,
                street=None,
                city=None,
                country_id=None
            )
        )
        
        errors = self.validator._validate_partner_info(invoice)
        
        self.assertEqual(len(errors), 1)
        self.assertIn('name is required', errors[0])
    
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
    
    def test_validate_partner_info_b2b_missing_city(self):
        """Test detection of missing city in B2B"""
        invoice = self._create_mock_invoice(
            partner_id=Mock(
                name='ABC Company',
                vat='1234567890',
                street='123 Main St',
                city=None,
                country_id=Mock(name='Jordan')
            )
        )
        
        errors = self.validator._validate_partner_info(invoice)
        
        self.assertEqual(len(errors), 1)
        self.assertIn('city is required', errors[0])
    
    def test_validate_partner_info_b2b_missing_country(self):
        """Test detection of missing country in B2B"""
        invoice = self._create_mock_invoice(
            partner_id=Mock(
                name='ABC Company',
                vat='1234567890',
                street='123 Main St',
                city='Amman',
                country_id=None
            )
        )
        
        errors = self.validator._validate_partner_info(invoice)
        
        self.assertEqual(len(errors), 1)
        self.assertIn('country is required', errors[0])
    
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
    
    def test_validate_partner_info_no_partner(self):
        """Test validation with no partner (handled by required fields)"""
        invoice = self._create_mock_invoice(partner_id=None)
        
        errors = self.validator._validate_partner_info(invoice)
        
        self.assertEqual(len(errors), 0)


if __name__ == '__main__':
    unittest.main()
