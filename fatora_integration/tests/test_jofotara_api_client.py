# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
Unit tests for JoFotaraAPIClient

Tests the API client implementation including:
- Header construction with Bearer authentication
- Authentication method
- Invoice submission
- Response handling
- Retry logic with exponential backoff
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import requests
from lib.jofotara_api_client import JoFotaraAPIClient


class TestJoFotaraAPIClient(unittest.TestCase):
    """Test cases for JoFotaraAPIClient"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.api_endpoint = "https://api.jofotara.gov.jo/v1"
        self.bearer_token = "test_token_12345"
        self.company_tax_id = "1234567890"
        
        self.client = JoFotaraAPIClient(
            api_endpoint=self.api_endpoint,
            bearer_token=self.bearer_token,
            company_tax_id=self.company_tax_id
        )
    
    def test_init(self):
        """Test client initialization"""
        self.assertEqual(self.client.api_endpoint, self.api_endpoint)
        self.assertEqual(self.client.bearer_token, self.bearer_token)
        self.assertEqual(self.client.company_tax_id, self.company_tax_id)
        self.assertIsNotNone(self.client.session)
        self.assertEqual(self.client.connection_timeout, 10)
        self.assertEqual(self.client.read_timeout, 30)
        self.assertEqual(self.client.total_timeout, 45)
    
    def test_build_headers(self):
        """Test HTTP header construction with Bearer authentication"""
        headers = self.client._build_headers()
        
        self.assertIn('Authorization', headers)
        self.assertEqual(headers['Authorization'], f'Bearer {self.bearer_token}')
        self.assertEqual(headers['Content-Type'], 'application/json')
        self.assertEqual(headers['Accept'], 'application/json')
    
    def test_handle_response_success(self):
        """Test handling successful API response"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'status': 'success',
            'data': {
                'reference': 'ISTD-123',
                'qr_code': {
                    'image': 'base64_image_data',
                    'text': 'QR_TEXT'
                }
            }
        }
        
        result = self.client._handle_response(mock_response)
        
        self.assertTrue(result['success'])
        self.assertIn('data', result)
        self.assertEqual(result['data']['reference'], 'ISTD-123')
    
    def test_handle_response_validation_error(self):
        """Test handling validation error (HTTP 400)"""
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.json.return_value = {
            'status': 'error',
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Invalid tax rate',
                'details': {'field': 'tax_rate', 'value': '15'}
            }
        }
        
        result = self.client._handle_response(mock_response)
        
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        self.assertIn('Invalid tax rate', result['error'])
    
    def test_handle_response_auth_error(self):
        """Test handling authentication error (HTTP 401)"""
        mock_response = Mock()
        mock_response.status_code = 401
        mock_response.json.return_value = {
            'status': 'error',
            'error': {
                'code': 'UNAUTHORIZED',
                'message': 'Invalid bearer token'
            }
        }
        
        result = self.client._handle_response(mock_response)
        
        self.assertFalse(result['success'])
        self.assertIn('Invalid bearer token', result['error'])
    
    def test_handle_response_server_error(self):
        """Test handling server error (HTTP 500)"""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.json.return_value = {}
        
        result = self.client._handle_response(mock_response)
        
        self.assertFalse(result['success'])
        self.assertIn('Server error', result['error'])
    
    def test_handle_response_invalid_json(self):
        """Test handling invalid JSON response"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.side_effect = ValueError("Invalid JSON")
        mock_response.text = "Not a JSON response"
        
        result = self.client._handle_response(mock_response)
        
        self.assertFalse(result['success'])
        self.assertIn('Invalid response format', result['error'])
    
    @patch('time.sleep')  # Mock sleep to speed up tests
    def test_retry_request_success_first_attempt(self, mock_sleep):
        """Test retry logic succeeds on first attempt"""
        mock_response = Mock()
        mock_response.status_code = 200
        
        request_func = Mock(return_value=mock_response)
        
        result = self.client._retry_request(request_func, max_retries=3)
        
        self.assertEqual(result, mock_response)
        self.assertEqual(request_func.call_count, 1)
        mock_sleep.assert_not_called()
    
    @patch('time.sleep')
    def test_retry_request_network_error_with_retry(self, mock_sleep):
        """Test retry logic with network errors"""
        mock_response = Mock()
        mock_response.status_code = 200
        
        # Fail twice, then succeed
        request_func = Mock(side_effect=[
            requests.exceptions.ConnectionError("Network error"),
            requests.exceptions.Timeout("Timeout"),
            mock_response
        ])
        
        result = self.client._retry_request(request_func, max_retries=3)
        
        self.assertEqual(result, mock_response)
        self.assertEqual(request_func.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)  # Sleep between retries
        
        # Verify exponential backoff delays
        mock_sleep.assert_any_call(1)  # First retry delay
        mock_sleep.assert_any_call(2)  # Second retry delay
    
    @patch('time.sleep')
    def test_retry_request_auth_error_no_retry(self, mock_sleep):
        """Test that authentication errors are not retried"""
        mock_response = Mock()
        mock_response.status_code = 401
        
        request_func = Mock(return_value=mock_response)
        
        result = self.client._retry_request(request_func, max_retries=3)
        
        self.assertEqual(result, mock_response)
        self.assertEqual(request_func.call_count, 1)  # No retries
        mock_sleep.assert_not_called()
    
    @patch('time.sleep')
    def test_retry_request_validation_error_no_retry(self, mock_sleep):
        """Test that validation errors (400) are not retried"""
        mock_response = Mock()
        mock_response.status_code = 400
        
        request_func = Mock(return_value=mock_response)
        
        result = self.client._retry_request(request_func, max_retries=3)
        
        self.assertEqual(result, mock_response)
        self.assertEqual(request_func.call_count, 1)  # No retries
        mock_sleep.assert_not_called()
    
    @patch('time.sleep')
    def test_retry_request_server_error_with_retry(self, mock_sleep):
        """Test that server errors (5xx) are retried"""
        mock_response_error = Mock()
        mock_response_error.status_code = 503
        
        mock_response_success = Mock()
        mock_response_success.status_code = 200
        
        # Fail twice with server error, then succeed
        request_func = Mock(side_effect=[
            mock_response_error,
            mock_response_error,
            mock_response_success
        ])
        
        result = self.client._retry_request(request_func, max_retries=3)
        
        self.assertEqual(result, mock_response_success)
        self.assertEqual(request_func.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)
    
    @patch('time.sleep')
    def test_retry_request_exhausted(self, mock_sleep):
        """Test that exception is raised when all retries are exhausted"""
        request_func = Mock(side_effect=requests.exceptions.ConnectionError("Network error"))
        
        with self.assertRaises(requests.exceptions.ConnectionError):
            self.client._retry_request(request_func, max_retries=3)
        
        self.assertEqual(request_func.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)
    
    @patch.object(JoFotaraAPIClient, '_retry_request')
    @patch.object(JoFotaraAPIClient, '_handle_response')
    def test_authenticate_success(self, mock_handle_response, mock_retry_request):
        """Test successful authentication"""
        mock_response = Mock()
        mock_retry_request.return_value = mock_response
        mock_handle_response.return_value = {
            'success': True,
            'data': {}
        }
        
        result = self.client.authenticate()
        
        self.assertTrue(result['success'])
        self.assertIn('Successfully connected', result['message'])
        mock_retry_request.assert_called_once()
    
    @patch.object(JoFotaraAPIClient, '_retry_request')
    @patch.object(JoFotaraAPIClient, '_handle_response')
    def test_authenticate_failure(self, mock_handle_response, mock_retry_request):
        """Test failed authentication"""
        mock_response = Mock()
        mock_retry_request.return_value = mock_response
        mock_handle_response.return_value = {
            'success': False,
            'error': 'Invalid token'
        }
        
        result = self.client.authenticate()
        
        self.assertFalse(result['success'])
        self.assertIn('Invalid token', result['message'])
    
    @patch.object(JoFotaraAPIClient, '_retry_request')
    def test_authenticate_connection_error(self, mock_retry_request):
        """Test authentication with connection error"""
        mock_retry_request.side_effect = requests.exceptions.ConnectionError("Network error")
        
        result = self.client.authenticate()
        
        self.assertFalse(result['success'])
        self.assertIn('Connection error', result['message'])
    
    @patch.object(JoFotaraAPIClient, '_retry_request')
    @patch.object(JoFotaraAPIClient, '_handle_response')
    def test_submit_invoice_success(self, mock_handle_response, mock_retry_request):
        """Test successful invoice submission"""
        mock_response = Mock()
        mock_retry_request.return_value = mock_response
        mock_handle_response.return_value = {
            'success': True,
            'data': {
                'reference': 'ISTD-2025-123456',
                'validation_date': '2025-01-15T10:30:00Z',
                'qr_code': {
                    'image': 'base64_encoded_image',
                    'text': 'ISTD|1234567890|INV001|2025-01-15|1160.00|160.00'
                }
            }
        }
        
        invoice_data = {
            'header': {
                'invoice_number': 'INV001',
                'invoice_date': '2025-01-15'
            }
        }
        
        result = self.client.submit_invoice(invoice_data)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['reference'], 'ISTD-2025-123456')
        self.assertEqual(result['qr_code'], 'base64_encoded_image')
        self.assertEqual(result['qr_text'], 'ISTD|1234567890|INV001|2025-01-15|1160.00|160.00')
        mock_retry_request.assert_called_once()
    
    @patch.object(JoFotaraAPIClient, '_retry_request')
    @patch.object(JoFotaraAPIClient, '_handle_response')
    def test_submit_invoice_failure(self, mock_handle_response, mock_retry_request):
        """Test failed invoice submission"""
        mock_response = Mock()
        mock_retry_request.return_value = mock_response
        mock_handle_response.return_value = {
            'success': False,
            'error': 'Invalid tax rate'
        }
        
        invoice_data = {'header': {}}
        
        result = self.client.submit_invoice(invoice_data)
        
        self.assertFalse(result['success'])
        self.assertIn('Invalid tax rate', result['error'])
    
    @patch.object(JoFotaraAPIClient, '_retry_request')
    def test_submit_invoice_connection_error(self, mock_retry_request):
        """Test invoice submission with connection error"""
        mock_retry_request.side_effect = requests.exceptions.ConnectionError("Network error")
        
        invoice_data = {'header': {}}
        
        result = self.client.submit_invoice(invoice_data)
        
        self.assertFalse(result['success'])
        self.assertIn('Connection error', result['error'])


if __name__ == '__main__':
    unittest.main()
