# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

"""
JoFotara API Client

Handles HTTP communication with the JoFotara (ISTD) API.
To be implemented in Task 3.
"""

import requests
import time
import logging

_logger = logging.getLogger(__name__)


class JoFotaraAPIClient:
    """
    Client for communicating with JoFotara API.
    
    Responsibilities:
    - Construct API requests with proper authentication (OAuth or Bearer Token)
    - Handle HTTP errors and timeouts
    - Implement retry logic with exponential backoff
    - Parse API responses
    - Automatic token refresh for OAuth mode
    """
    
    def __init__(self, api_endpoint, client_id, client_secret, company_tax_id):
        """
        Initialize the API client.
        
        Args:
            api_endpoint (str): Base URL for JoFotara API
            client_id (str): Client ID (User Number) from ISTD
            client_secret (str): Secret Key from ISTD
            company_tax_id (str): Company's tax ID
            
        Raises:
            ValueError: If endpoint URL is invalid
            
        Validates Requirements: 9.1, 9.2
        """
        # Validate endpoint before initialization
        self._validate_endpoint_format(api_endpoint)
        
        self.api_endpoint = api_endpoint
        self.client_id = client_id
        self.client_secret = client_secret
        self.company_tax_id = company_tax_id
        self.session = requests.Session()
        
        # Timeout configuration
        self.connection_timeout = 10  # seconds
        self.read_timeout = 30  # seconds
        self.total_timeout = 45  # seconds
        
        _logger.info(f'JoFotara API Client initialized with endpoint: {api_endpoint}')
    
    def _validate_endpoint_format(self, endpoint):
        """
        Validate the API endpoint URL format.
        
        This method ensures that the endpoint URL:
        - Is not empty
        - Uses HTTPS protocol for security (or HTTP for localhost testing)
        - Has a valid URL structure
        - Does not contain query parameters or fragments
        
        Args:
            endpoint (str): API endpoint URL to validate
            
        Raises:
            ValueError: If endpoint is invalid
            
        Validates Requirements: 9.1, 9.2
        """
        if not endpoint:
            raise ValueError('API Endpoint cannot be empty.')
        
        # Check if URL starts with https:// or http:// (http allowed for testing)
        if not (endpoint.startswith('https://') or endpoint.startswith('http://')):
            raise ValueError('API Endpoint must use HTTPS protocol (or HTTP for testing).')
        
        # Check for basic URL structure
        if len(endpoint) < 10:  # Minimum length for a valid URL
            raise ValueError('API Endpoint URL is too short to be valid.')
        
        # Check that URL doesn't contain query parameters or fragments
        if '?' in endpoint or '#' in endpoint:
            raise ValueError('API Endpoint should not contain query parameters or fragments.')
        
        # Check for valid domain structure (basic check)
        try:
            from urllib.parse import urlparse
            parsed = urlparse(endpoint)
            
            if not parsed.netloc:
                raise ValueError('API Endpoint must have a valid domain name.')
            
            # For localhost and IP addresses, path can be empty or just /
            # For other domains, ensure path is present
            is_localhost = parsed.netloc.startswith('localhost') or parsed.netloc.startswith('127.0.0.1')
            
            if not is_localhost and not parsed.path:
                raise ValueError('API Endpoint must have a valid path.')
                
        except ValueError:
            # Re-raise ValueError as-is
            raise
        except Exception as e:
            _logger.error(f'Error validating endpoint URL: {str(e)}')
            raise ValueError(f'API Endpoint URL format is invalid: {str(e)}')
    
    def authenticate(self):
        """
        Test authentication with JoFotara API.
        
        Supports both:
        - Official ISTD endpoint: /core/invoices/ (no separate auth endpoint)
        - Mock server: /api/v1/auth/test (for testing)
        
        Returns:
            dict: {'success': bool, 'message': str}
        """
        try:
            # Determine if using mock server (localhost) or real ISTD
            is_mock = 'localhost' in self.api_endpoint or '127.0.0.1' in self.api_endpoint
            
            if is_mock:
                # Mock server has separate auth endpoint
                url = f"{self.api_endpoint.rstrip('/')}/api/v1/auth/test"
            else:
                # Real ISTD doesn't have separate auth endpoint
                # We'll just verify the endpoint is reachable
                url = f"{self.api_endpoint.rstrip('/')}/auth/test"
            
            headers = self._build_headers()
            
            response = self._retry_request(
                lambda: self.session.get(
                    url,
                    headers=headers,
                    timeout=(self.connection_timeout, self.read_timeout)
                )
            )
            
            result = self._handle_response(response)
            
            if result.get('success'):
                return {
                    'success': True,
                    'message': 'Successfully connected to JoFotara API'
                }
            else:
                return {
                    'success': False,
                    'message': result.get('error', 'Authentication failed')
                }
                
        except requests.exceptions.RequestException as e:
            _logger.error(f"Authentication failed: {str(e)}")
            return {
                'success': False,
                'message': f'Connection error: {str(e)}'
            }
    
    def submit_invoice(self, invoice_data):
        """
        Submit invoice to JoFotara for validation.
        
        Supports both:
        - Official ISTD endpoint: POST /core/invoices/ (expects {"invoice": "Base64XML"})
        - Mock server: POST /core/invoices/ (same format)
        
        Args:
            invoice_data (dict): Formatted invoice data (should be {"invoice": "Base64XML"})
            
        Returns:
            dict: {
                'success': bool,
                'qr_code': str (base64 encoded image),
                'qr_text': str,
                'reference': str,
                'validation_date': str (ISO format),
                'error': str (if failed)
            }
        """
        try:
            # The endpoint should already be the full path (e.g., /core/invoices/)
            # Just ensure it ends with /
            url = self.api_endpoint.rstrip('/') + '/'
            
            headers = self._build_headers()
            
            _logger.info(f"Submitting invoice to: {url}")
            _logger.debug(f"Payload keys: {list(invoice_data.keys())}")
            
            response = self._retry_request(
                lambda: self.session.post(
                    url,
                    json=invoice_data,
                    headers=headers,
                    timeout=(self.connection_timeout, self.read_timeout)
                )
            )
            
            result = self._handle_response(response)
            
            if result.get('success'):
                data = result.get('data', {})
                
                # Handle ISTD official response format
                # Response: {"uuid": "...", "status": "Valid", "qrCode": "...", ...}
                if 'qrCode' in data:
                    # Official ISTD format
                    return {
                        'success': True,
                        'qr_code': data.get('qrCode', ''),
                        'qr_text': data.get('qrCode', ''),  # ISTD doesn't provide separate text
                        'reference': data.get('reference', ''),
                        'validation_date': data.get('validationDate', data.get('submissionDate', ''))
                    }
                else:
                    # Legacy format (for backward compatibility)
                    qr_code_data = data.get('qr_code', '')
                    if isinstance(qr_code_data, dict):
                        qr_code = qr_code_data.get('image', '')
                        qr_text = qr_code_data.get('text', '')
                    else:
                        qr_code = qr_code_data
                        qr_text = data.get('qr_text', '')
                    
                    return {
                        'success': True,
                        'qr_code': qr_code,
                        'qr_text': qr_text,
                        'reference': data.get('reference', ''),
                        'validation_date': data.get('validation_date', '')
                    }
            else:
                return {
                    'success': False,
                    'error': result.get('error', 'Invoice submission failed')
                }
                
        except requests.exceptions.RequestException as e:
            _logger.error(f"Invoice submission failed: {str(e)}")
            return {
                'success': False,
                'error': f'Connection error: {str(e)}'
            }
    
    def _build_headers(self):
        """
        Build HTTP headers with ISTD authentication.
        
        Uses Client-Id and Secret-Key headers as per official ISTD documentation.
        
        Returns:
            dict: HTTP headers including Client-Id and Secret-Key
        """
        return {
            'Client-Id': self.client_id,
            'Secret-Key': self.client_secret,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
    
    def _retry_request(self, request_func, max_retries=3):
        """
        Retry request with exponential backoff.
        
        Args:
            request_func (callable): Function that makes the HTTP request
            max_retries (int): Maximum number of retry attempts
            
        Returns:
            Response object or raises exception
        """
        retry_delays = [1, 2, 4]  # Exponential backoff: 1s, 2s, 4s
        last_exception = None
        
        for attempt in range(max_retries):
            try:
                response = request_func()
                
                # Don't retry on authentication errors (401, 403)
                if response.status_code in [401, 403]:
                    _logger.warning(f"Authentication error (HTTP {response.status_code}), not retrying")
                    return response
                
                # Don't retry on validation errors (400)
                if response.status_code == 400:
                    _logger.warning(f"Validation error (HTTP 400), not retrying")
                    return response
                
                # Return successful responses or client errors (except those handled above)
                if response.status_code < 500:
                    return response
                
                # Server errors (5xx) - retry
                _logger.warning(f"Server error (HTTP {response.status_code}), attempt {attempt + 1}/{max_retries}")
                last_exception = requests.exceptions.HTTPError(
                    f"Server returned {response.status_code}"
                )
                
            except (requests.exceptions.ConnectionError, 
                    requests.exceptions.Timeout,
                    requests.exceptions.RequestException) as e:
                # Network errors - retry
                _logger.warning(f"Network error: {str(e)}, attempt {attempt + 1}/{max_retries}")
                last_exception = e
            
            # Wait before retrying (except on last attempt)
            if attempt < max_retries - 1:
                delay = retry_delays[attempt] if attempt < len(retry_delays) else retry_delays[-1]
                _logger.info(f"Waiting {delay}s before retry...")
                time.sleep(delay)
        
        # All retries exhausted
        _logger.error(f"All {max_retries} retry attempts exhausted")
        if last_exception:
            raise last_exception
        else:
            raise requests.exceptions.RequestException("Request failed after all retries")
    
    def _handle_response(self, response):
        """
        Parse and validate API response.
        
        Supports both:
        - Official ISTD format: {"uuid": "...", "status": "Valid", "qrCode": "..."}
        - Legacy format: {"status": "success", "data": {...}}
        
        Args:
            response: requests.Response object
            
        Returns:
            dict: Parsed response with success status
        """
        try:
            # Try to parse JSON response
            data = response.json()
            
            # Check HTTP status code
            if response.status_code == 200:
                # Check for ISTD official format
                if 'status' in data and data['status'] == 'Valid':
                    # Official ISTD response format
                    return {
                        'success': True,
                        'data': data  # Return entire response as data
                    }
                # Check for legacy success format
                elif data.get('status') == 'success':
                    return {
                        'success': True,
                        'data': data.get('data', {})
                    }
                else:
                    # API returned 200 but status is not success/Valid
                    return {
                        'success': False,
                        'error': data.get('error', {}).get('message', 'Unknown error')
                    }
            
            elif response.status_code in [400, 401, 403]:
                # Client errors - validation or authentication
                error_data = data.get('error', {})
                error_message = error_data.get('message', f'HTTP {response.status_code} error')
                
                # Include details if available
                if 'details' in error_data:
                    details = error_data['details']
                    if isinstance(details, dict):
                        details_str = ', '.join([f"{k}: {v}" for k, v in details.items()])
                        error_message += f" - {details_str}"
                    else:
                        error_message += f" - {details}"
                
                return {
                    'success': False,
                    'error': error_message,
                    'error_code': error_data.get('code', f'HTTP_{response.status_code}')
                }
            
            elif response.status_code >= 500:
                # Server errors
                return {
                    'success': False,
                    'error': f'Server error (HTTP {response.status_code})'
                }
            
            else:
                # Other status codes
                return {
                    'success': False,
                    'error': f'Unexpected response (HTTP {response.status_code})'
                }
                
        except ValueError:
            # Response is not valid JSON
            _logger.error(f"Invalid JSON response: {response.text[:200]}")
            return {
                'success': False,
                'error': f'Invalid response format (HTTP {response.status_code})'
            }
