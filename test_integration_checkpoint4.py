#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Integration test for Checkpoint 4: Test API client and configuration

This script tests:
1. API client initialization
2. Connection test with mock API
3. Bearer token authentication
4. Error handling for various scenarios
"""

import sys
import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread
import time
import requests

# Add module to path
sys.path.insert(0, 'l10n_jo_edi_jofotara')

from lib.jofotara_api_client import JoFotaraAPIClient


class MockJoFotaraAPI(BaseHTTPRequestHandler):
    """Mock JoFotara API server for testing"""
    
    def log_message(self, format, *args):
        """Suppress default logging"""
        pass
    
    def do_GET(self):
        """Handle GET requests (authentication test)"""
        if self.path == '/auth/test':
            # Check Authorization header
            auth_header = self.headers.get('Authorization', '')
            
            if not auth_header.startswith('Bearer '):
                # Missing or invalid auth header
                self.send_response(401)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                response = {
                    'status': 'error',
                    'error': {
                        'code': 'UNAUTHORIZED',
                        'message': 'Missing or invalid Bearer token'
                    }
                }
                self.wfile.write(json.dumps(response).encode())
                return
            
            token = auth_header.replace('Bearer ', '')
            
            if token == 'valid_token_12345':
                # Valid token
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                response = {
                    'status': 'success',
                    'data': {
                        'message': 'Authentication successful'
                    }
                }
                self.wfile.write(json.dumps(response).encode())
            elif token == 'invalid_token':
                # Invalid token
                self.send_response(401)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                response = {
                    'status': 'error',
                    'error': {
                        'code': 'UNAUTHORIZED',
                        'message': 'Invalid bearer token'
                    }
                }
                self.wfile.write(json.dumps(response).encode())
            else:
                # Other tokens - simulate server error for testing retry
                self.send_response(503)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                response = {
                    'status': 'error',
                    'error': {
                        'code': 'SERVICE_UNAVAILABLE',
                        'message': 'Service temporarily unavailable'
                    }
                }
                self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        """Handle POST requests (invoice submission)"""
        if self.path == '/invoices/submit':
            # Check Authorization header
            auth_header = self.headers.get('Authorization', '')
            
            if not auth_header.startswith('Bearer '):
                self.send_response(401)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                response = {
                    'status': 'error',
                    'error': {
                        'code': 'UNAUTHORIZED',
                        'message': 'Missing or invalid Bearer token'
                    }
                }
                self.wfile.write(json.dumps(response).encode())
                return
            
            # Read request body
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            
            try:
                invoice_data = json.loads(body.decode())
            except:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                response = {
                    'status': 'error',
                    'error': {
                        'code': 'INVALID_JSON',
                        'message': 'Invalid JSON in request body'
                    }
                }
                self.wfile.write(json.dumps(response).encode())
                return
            
            # Simulate successful submission
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            response = {
                'status': 'success',
                'data': {
                    'reference': 'ISTD-2025-123456',
                    'validation_date': '2025-01-15T10:30:00Z',
                    'qr_code': {
                        'image': 'base64_encoded_qr_image_data',
                        'text': 'ISTD|1234567890|INV001|2025-01-15|1160.00|160.00'
                    }
                }
            }
            self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.end_headers()


def start_mock_server(port=8888):
    """Start mock API server in background thread"""
    server = HTTPServer(('localhost', port), MockJoFotaraAPI)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.5)  # Give server time to start
    return server


def test_api_client_initialization():
    """Test 1: API client initialization"""
    print("\n" + "="*70)
    print("TEST 1: API Client Initialization")
    print("="*70)
    
    client = JoFotaraAPIClient(
        api_endpoint="http://localhost:8888",
        bearer_token="test_token",
        company_tax_id="1234567890"
    )
    
    assert client.api_endpoint == "http://localhost:8888"
    assert client.bearer_token == "test_token"
    assert client.company_tax_id == "1234567890"
    assert client.connection_timeout == 10
    assert client.read_timeout == 30
    assert client.total_timeout == 45
    
    print("✓ API client initialized correctly")
    print("✓ All configuration parameters set")
    print("✓ Timeout values configured")
    return True


def test_bearer_token_authentication():
    """Test 2: Bearer token authentication in headers"""
    print("\n" + "="*70)
    print("TEST 2: Bearer Token Authentication")
    print("="*70)
    
    client = JoFotaraAPIClient(
        api_endpoint="http://localhost:8888",
        bearer_token="valid_token_12345",
        company_tax_id="1234567890"
    )
    
    headers = client._build_headers()
    
    assert 'Authorization' in headers
    assert headers['Authorization'] == 'Bearer valid_token_12345'
    assert headers['Content-Type'] == 'application/json'
    assert headers['Accept'] == 'application/json'
    
    print("✓ Authorization header contains Bearer token")
    print("✓ Content-Type set to application/json")
    print("✓ Accept header set correctly")
    return True


def test_successful_connection():
    """Test 3: Successful connection test"""
    print("\n" + "="*70)
    print("TEST 3: Successful Connection Test")
    print("="*70)
    
    client = JoFotaraAPIClient(
        api_endpoint="http://localhost:8888",
        bearer_token="valid_token_12345",
        company_tax_id="1234567890"
    )
    
    result = client.authenticate()
    
    assert result['success'] == True
    assert 'Successfully connected' in result['message']
    
    print("✓ Connection test succeeded")
    print(f"✓ Message: {result['message']}")
    return True


def test_authentication_failure():
    """Test 4: Authentication failure with invalid token"""
    print("\n" + "="*70)
    print("TEST 4: Authentication Failure (Invalid Token)")
    print("="*70)
    
    client = JoFotaraAPIClient(
        api_endpoint="http://localhost:8888",
        bearer_token="invalid_token",
        company_tax_id="1234567890"
    )
    
    result = client.authenticate()
    
    assert result['success'] == False
    assert 'Invalid bearer token' in result['message']
    
    print("✓ Authentication failed as expected")
    print(f"✓ Error message: {result['message']}")
    return True


def test_connection_error():
    """Test 5: Connection error handling"""
    print("\n" + "="*70)
    print("TEST 5: Connection Error Handling")
    print("="*70)
    
    # Use invalid endpoint to trigger connection error
    client = JoFotaraAPIClient(
        api_endpoint="http://localhost:9999",  # Non-existent server
        bearer_token="valid_token_12345",
        company_tax_id="1234567890"
    )
    
    result = client.authenticate()
    
    assert result['success'] == False
    assert 'Connection error' in result['message']
    
    print("✓ Connection error handled gracefully")
    print(f"✓ Error message: {result['message']}")
    return True


def test_invoice_submission():
    """Test 6: Invoice submission"""
    print("\n" + "="*70)
    print("TEST 6: Invoice Submission")
    print("="*70)
    
    client = JoFotaraAPIClient(
        api_endpoint="http://localhost:8888",
        bearer_token="valid_token_12345",
        company_tax_id="1234567890"
    )
    
    invoice_data = {
        'header': {
            'invoice_number': 'INV001',
            'invoice_date': '2025-01-15',
            'invoice_type': 'B2B',
            'currency': 'JOD'
        },
        'lines': [
            {
                'line_number': 1,
                'description': 'Test Product',
                'quantity': 10.0,
                'unit_price': 100.0,
                'tax_rate': 16.0
            }
        ]
    }
    
    result = client.submit_invoice(invoice_data)
    
    assert result['success'] == True
    assert result['reference'] == 'ISTD-2025-123456'
    assert 'qr_code' in result
    assert 'qr_text' in result
    
    print("✓ Invoice submitted successfully")
    print(f"✓ ISTD Reference: {result['reference']}")
    print(f"✓ QR Code received: {result['qr_code'][:50]}...")
    print(f"✓ QR Text: {result['qr_text']}")
    return True


def run_all_tests():
    """Run all integration tests"""
    print("\n" + "="*70)
    print("CHECKPOINT 4: API CLIENT AND CONFIGURATION INTEGRATION TESTS")
    print("="*70)
    print("\nStarting mock JoFotara API server on http://localhost:8888...")
    
    # Start mock server
    server = start_mock_server(8888)
    print("✓ Mock API server started")
    
    try:
        tests = [
            test_api_client_initialization,
            test_bearer_token_authentication,
            test_successful_connection,
            test_authentication_failure,
            test_connection_error,
            test_invoice_submission,
        ]
        
        passed = 0
        failed = 0
        
        for test in tests:
            try:
                if test():
                    passed += 1
            except AssertionError as e:
                print(f"✗ Test failed: {e}")
                failed += 1
            except Exception as e:
                print(f"✗ Test error: {e}")
                failed += 1
        
        # Summary
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)
        print(f"Total tests: {len(tests)}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        
        if failed == 0:
            print("\n✓ ALL TESTS PASSED - Checkpoint 4 Complete!")
            print("\nVerified:")
            print("  • API client initialization works correctly")
            print("  • Bearer token authentication is implemented")
            print("  • Connection test succeeds with valid credentials")
            print("  • Authentication errors are handled properly")
            print("  • Connection errors are handled gracefully")
            print("  • Invoice submission works with mock API")
            return True
        else:
            print(f"\n✗ {failed} test(s) failed")
            return False
            
    finally:
        # Shutdown mock server
        server.shutdown()
        print("\n✓ Mock API server stopped")


if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
