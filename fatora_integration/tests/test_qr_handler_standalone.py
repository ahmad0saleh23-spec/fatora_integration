#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Standalone unit tests for JoFotaraQRHandler class.

These tests can be run without Odoo environment.
"""

import sys
import os
import base64
import unittest

# Add parent directory to path to import the handler
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from lib.jofotara_qr_handler import JoFotaraQRHandler


class TestJoFotaraQRHandler(unittest.TestCase):
    """Test cases for JoFotaraQRHandler class"""
    
    def setUp(self):
        self.handler = JoFotaraQRHandler()
        
        # Valid QR code data for testing
        self.valid_qr_text = "ISTD|1234567890|INV/2025/0001|2025-01-15|1160.00|160.00"
        
        # Generate a valid base64 image for testing
        self.valid_qr_image = self.handler.generate_qr_image(self.valid_qr_text)
        self.valid_qr_image_base64 = base64.b64encode(self.valid_qr_image).decode('utf-8')
    
    # ========== validate_qr_format() tests ==========
    
    def test_validate_qr_format_valid(self):
        """Test validation of valid QR code format"""
        result = self.handler.validate_qr_format(self.valid_qr_text)
        self.assertTrue(result, "Valid QR format should pass validation")
    
    def test_validate_qr_format_empty_string(self):
        """Test validation rejects empty string"""
        result = self.handler.validate_qr_format("")
        self.assertFalse(result, "Empty string should fail validation")
    
    def test_validate_qr_format_none(self):
        """Test validation rejects None"""
        result = self.handler.validate_qr_format(None)
        self.assertFalse(result, "None should fail validation")
    
    def test_validate_qr_format_wrong_prefix(self):
        """Test validation rejects wrong prefix"""
        invalid_qr = "WRONG|1234567890|INV/2025/0001|2025-01-15|1160.00|160.00"
        result = self.handler.validate_qr_format(invalid_qr)
        self.assertFalse(result, "Wrong prefix should fail validation")
    
    def test_validate_qr_format_missing_parts(self):
        """Test validation rejects QR with missing parts"""
        invalid_qr = "ISTD|1234567890|INV/2025/0001|2025-01-15|1160.00"
        result = self.handler.validate_qr_format(invalid_qr)
        self.assertFalse(result, "Missing parts should fail validation")
    
    def test_validate_qr_format_too_many_parts(self):
        """Test validation rejects QR with too many parts"""
        invalid_qr = "ISTD|1234567890|INV/2025/0001|2025-01-15|1160.00|160.00|extra"
        result = self.handler.validate_qr_format(invalid_qr)
        self.assertFalse(result, "Too many parts should fail validation")
    
    def test_validate_qr_format_empty_tax_id(self):
        """Test validation rejects empty tax ID"""
        invalid_qr = "ISTD||INV/2025/0001|2025-01-15|1160.00|160.00"
        result = self.handler.validate_qr_format(invalid_qr)
        self.assertFalse(result, "Empty tax ID should fail validation")
    
    def test_validate_qr_format_empty_invoice_number(self):
        """Test validation rejects empty invoice number"""
        invalid_qr = "ISTD|1234567890||2025-01-15|1160.00|160.00"
        result = self.handler.validate_qr_format(invalid_qr)
        self.assertFalse(result, "Empty invoice number should fail validation")
    
    def test_validate_qr_format_invalid_date(self):
        """Test validation rejects invalid date format"""
        invalid_qr = "ISTD|1234567890|INV/2025/0001|15-01-2025|1160.00|160.00"
        result = self.handler.validate_qr_format(invalid_qr)
        self.assertFalse(result, "Invalid date format should fail validation")
    
    def test_validate_qr_format_invalid_total(self):
        """Test validation rejects invalid total amount"""
        invalid_qr = "ISTD|1234567890|INV/2025/0001|2025-01-15|invalid|160.00"
        result = self.handler.validate_qr_format(invalid_qr)
        self.assertFalse(result, "Invalid total amount should fail validation")
    
    def test_validate_qr_format_invalid_tax(self):
        """Test validation rejects invalid tax amount"""
        invalid_qr = "ISTD|1234567890|INV/2025/0001|2025-01-15|1160.00|abc"
        result = self.handler.validate_qr_format(invalid_qr)
        self.assertFalse(result, "Invalid tax amount should fail validation")
    
    def test_validate_qr_format_valid_with_decimals(self):
        """Test validation accepts amounts with decimals"""
        valid_qr = "ISTD|1234567890|INV/2025/0001|2025-01-15|1160.50|160.25"
        result = self.handler.validate_qr_format(valid_qr)
        self.assertTrue(result, "Valid amounts with decimals should pass")
    
    def test_validate_qr_format_valid_without_decimals(self):
        """Test validation accepts amounts without decimals"""
        valid_qr = "ISTD|1234567890|INV/2025/0001|2025-01-15|1160|160"
        result = self.handler.validate_qr_format(valid_qr)
        self.assertTrue(result, "Valid amounts without decimals should pass")
    
    # ========== decode_base64_image() tests ==========
    
    def test_decode_base64_image_valid(self):
        """Test decoding valid base64 image"""
        result = self.handler.decode_base64_image(self.valid_qr_image_base64)
        self.assertIsInstance(result, bytes, "Should return bytes")
        self.assertGreater(len(result), 0, "Decoded image should not be empty")
    
    def test_decode_base64_image_empty_string(self):
        """Test decoding empty string raises ValueError"""
        with self.assertRaises(ValueError):
            self.handler.decode_base64_image("")
    
    def test_decode_base64_image_none(self):
        """Test decoding None raises ValueError"""
        with self.assertRaises(ValueError):
            self.handler.decode_base64_image(None)
    
    def test_decode_base64_image_invalid_base64(self):
        """Test decoding invalid base64 raises ValueError"""
        with self.assertRaises(ValueError):
            self.handler.decode_base64_image("not-valid-base64!!!")
    
    def test_decode_base64_image_with_data_uri(self):
        """Test decoding base64 with data URI prefix"""
        data_uri = f"data:image/png;base64,{self.valid_qr_image_base64}"
        result = self.handler.decode_base64_image(data_uri)
        self.assertIsInstance(result, bytes, "Should handle data URI prefix")
        self.assertGreater(len(result), 0, "Decoded image should not be empty")
    
    def test_decode_base64_image_with_whitespace(self):
        """Test decoding base64 with whitespace"""
        base64_with_whitespace = f"  {self.valid_qr_image_base64}  \n"
        result = self.handler.decode_base64_image(base64_with_whitespace)
        self.assertIsInstance(result, bytes, "Should handle whitespace")
        self.assertGreater(len(result), 0, "Decoded image should not be empty")
    
    # ========== generate_qr_image() tests ==========
    
    def test_generate_qr_image_valid(self):
        """Test generating QR image from valid text"""
        result = self.handler.generate_qr_image(self.valid_qr_text)
        self.assertIsInstance(result, bytes, "Should return bytes")
        self.assertGreater(len(result), 0, "Generated image should not be empty")
    
    def test_generate_qr_image_empty_string(self):
        """Test generating QR image from empty string raises ValueError"""
        with self.assertRaises(ValueError):
            self.handler.generate_qr_image("")
    
    def test_generate_qr_image_none(self):
        """Test generating QR image from None raises ValueError"""
        with self.assertRaises(ValueError):
            self.handler.generate_qr_image(None)
    
    def test_generate_qr_image_long_text(self):
        """Test generating QR image from long text"""
        long_text = "ISTD|" + "1234567890" * 10 + "|INV/2025/0001|2025-01-15|1160.00|160.00"
        result = self.handler.generate_qr_image(long_text)
        self.assertIsInstance(result, bytes, "Should handle long text")
        self.assertGreater(len(result), 0, "Generated image should not be empty")
    
    def test_generate_qr_image_special_characters(self):
        """Test generating QR image with special characters"""
        text_with_special = "ISTD|1234567890|INV/2025/0001-ÄÖÜ|2025-01-15|1160.00|160.00"
        result = self.handler.generate_qr_image(text_with_special)
        self.assertIsInstance(result, bytes, "Should handle special characters")
        self.assertGreater(len(result), 0, "Generated image should not be empty")
    
    # ========== process_qr_code() tests ==========
    
    def test_process_qr_code_valid_with_image(self):
        """Test processing valid QR code with image"""
        qr_data = {
            'text': self.valid_qr_text,
            'image': self.valid_qr_image_base64
        }
        result = self.handler.process_qr_code(qr_data)
        
        self.assertTrue(result['valid'], "Should be valid")
        self.assertEqual(result['qr_text'], self.valid_qr_text, "Should preserve text")
        self.assertIsInstance(result['qr_code_binary'], bytes, "Should return binary data")
        self.assertGreater(len(result['qr_code_binary']), 0, "Binary data should not be empty")
        self.assertNotIn('error', result, "Should not have error")
    
    def test_process_qr_code_valid_without_image(self):
        """Test processing valid QR code without image (generates image)"""
        qr_data = {
            'text': self.valid_qr_text,
            'image': ''
        }
        result = self.handler.process_qr_code(qr_data)
        
        self.assertTrue(result['valid'], "Should be valid")
        self.assertEqual(result['qr_text'], self.valid_qr_text, "Should preserve text")
        self.assertIsInstance(result['qr_code_binary'], bytes, "Should generate binary data")
        self.assertGreater(len(result['qr_code_binary']), 0, "Generated binary should not be empty")
    
    def test_process_qr_code_invalid_format(self):
        """Test processing QR code with invalid format"""
        qr_data = {
            'text': 'INVALID|FORMAT',
            'image': ''
        }
        result = self.handler.process_qr_code(qr_data)
        
        self.assertFalse(result['valid'], "Should be invalid")
        self.assertIn('error', result, "Should have error message")
        self.assertEqual(result['error'], 'Invalid QR code format')
    
    def test_process_qr_code_empty_data(self):
        """Test processing empty QR data"""
        result = self.handler.process_qr_code(None)
        
        self.assertFalse(result['valid'], "Should be invalid")
        self.assertIn('error', result, "Should have error message")
        self.assertEqual(result['error'], 'QR data is empty')
    
    def test_process_qr_code_invalid_base64_image(self):
        """Test processing QR code with invalid base64 image (falls back to generation)"""
        qr_data = {
            'text': self.valid_qr_text,
            'image': 'invalid-base64!!!'
        }
        result = self.handler.process_qr_code(qr_data)
        
        # Should still succeed by generating image from text
        self.assertTrue(result['valid'], "Should be valid (generates image from text)")
        self.assertIsInstance(result['qr_code_binary'], bytes, "Should have binary data")
        self.assertGreater(len(result['qr_code_binary']), 0, "Binary data should not be empty")
    
    def test_process_qr_code_missing_text_key(self):
        """Test processing QR code with missing text key"""
        qr_data = {
            'image': self.valid_qr_image_base64
        }
        result = self.handler.process_qr_code(qr_data)
        
        self.assertFalse(result['valid'], "Should be invalid without text")
        self.assertIn('error', result, "Should have error message")
    
    def test_process_qr_code_missing_image_key(self):
        """Test processing QR code with missing image key (generates image)"""
        qr_data = {
            'text': self.valid_qr_text
        }
        result = self.handler.process_qr_code(qr_data)
        
        self.assertTrue(result['valid'], "Should be valid (generates image)")
        self.assertIsInstance(result['qr_code_binary'], bytes, "Should generate binary data")
    
    def test_process_qr_code_with_data_uri_image(self):
        """Test processing QR code with data URI image"""
        data_uri = f"data:image/png;base64,{self.valid_qr_image_base64}"
        qr_data = {
            'text': self.valid_qr_text,
            'image': data_uri
        }
        result = self.handler.process_qr_code(qr_data)
        
        self.assertTrue(result['valid'], "Should handle data URI")
        self.assertIsInstance(result['qr_code_binary'], bytes, "Should return binary data")
    
    # ========== Edge cases and integration tests ==========
    
    def test_roundtrip_generate_and_validate(self):
        """Test generating QR image and validating the text"""
        qr_text = "ISTD|9876543210|INV/2025/9999|2025-12-31|5000.00|800.00"
        
        # Generate image
        qr_image = self.handler.generate_qr_image(qr_text)
        self.assertIsInstance(qr_image, bytes)
        
        # Validate format
        is_valid = self.handler.validate_qr_format(qr_text)
        self.assertTrue(is_valid)
        
        # Process complete QR data
        qr_data = {
            'text': qr_text,
            'image': base64.b64encode(qr_image).decode('utf-8')
        }
        result = self.handler.process_qr_code(qr_data)
        self.assertTrue(result['valid'])
        self.assertEqual(result['qr_text'], qr_text)
    
    def test_process_qr_code_preserves_original_text(self):
        """Test that processing preserves the original QR text exactly"""
        qr_text = "ISTD|1234567890|INV/2025/0001|2025-01-15|1160.00|160.00"
        qr_data = {
            'text': qr_text,
            'image': ''
        }
        result = self.handler.process_qr_code(qr_data)
        
        self.assertEqual(result['qr_text'], qr_text, "Should preserve exact text")
    
    def test_validate_qr_format_with_different_date_formats(self):
        """Test validation with various date formats"""
        # Valid format
        valid = "ISTD|1234567890|INV/2025/0001|2025-01-15|1160.00|160.00"
        self.assertTrue(self.handler.validate_qr_format(valid))
        
        # Invalid formats
        invalid_formats = [
            "ISTD|1234567890|INV/2025/0001|2025/01/15|1160.00|160.00",  # Wrong separator
            "ISTD|1234567890|INV/2025/0001|15-01-2025|1160.00|160.00",  # Wrong order
            "ISTD|1234567890|INV/2025/0001|2025-1-15|1160.00|160.00",   # Missing zero padding
            "ISTD|1234567890|INV/2025/0001|25-01-15|1160.00|160.00",    # Two-digit year
        ]
        for invalid in invalid_formats:
            self.assertFalse(self.handler.validate_qr_format(invalid), 
                           f"Should reject invalid date format: {invalid}")
    
    def test_validate_qr_format_with_different_amount_formats(self):
        """Test validation with various amount formats"""
        # Valid formats
        valid_formats = [
            "ISTD|1234567890|INV/2025/0001|2025-01-15|1160|160",        # No decimals
            "ISTD|1234567890|INV/2025/0001|2025-01-15|1160.0|160.0",    # One decimal
            "ISTD|1234567890|INV/2025/0001|2025-01-15|1160.00|160.00",  # Two decimals
            "ISTD|1234567890|INV/2025/0001|2025-01-15|0.50|0.08",       # Less than 1
        ]
        for valid in valid_formats:
            self.assertTrue(self.handler.validate_qr_format(valid),
                          f"Should accept valid amount format: {valid}")
        
        # Invalid formats
        invalid_formats = [
            "ISTD|1234567890|INV/2025/0001|2025-01-15|1160.000|160.00",  # Three decimals
            "ISTD|1234567890|INV/2025/0001|2025-01-15|1,160.00|160.00",  # Comma separator
            "ISTD|1234567890|INV/2025/0001|2025-01-15|-1160.00|160.00",  # Negative
        ]
        for invalid in invalid_formats:
            self.assertFalse(self.handler.validate_qr_format(invalid),
                           f"Should reject invalid amount format: {invalid}")


def run_tests():
    """Run all tests and print results"""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestJoFotaraQRHandler)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n" + "="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("="*70)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
