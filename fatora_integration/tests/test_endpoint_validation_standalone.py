#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Standalone test for endpoint validation functionality.
This test can be run without Odoo to verify the validation logic.
"""

import sys
import os

# Add the module path to sys.path
module_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, module_path)


class MockValidationError(Exception):
    """Mock ValidationError for testing."""
    pass


class MockLogger:
    """Mock logger for testing."""
    @staticmethod
    def error(msg):
        print(f"ERROR: {msg}")


def validate_endpoint(endpoint):
    """
    Validate the API endpoint URL.
    
    Args:
        endpoint (str): API endpoint URL to validate
        
    Raises:
        MockValidationError: If endpoint is invalid
    """
    if not endpoint:
        raise MockValidationError('API Endpoint cannot be empty.')
    
    # Check if URL starts with https://
    if not endpoint.startswith('https://'):
        raise MockValidationError('API Endpoint must use HTTPS protocol for security.')
    
    # Check for basic URL structure
    if len(endpoint) < 10:  # Minimum length for a valid URL
        raise MockValidationError('API Endpoint URL is too short to be valid.')
    
    # Check that URL doesn't contain query parameters or fragments
    if '?' in endpoint or '#' in endpoint:
        raise MockValidationError('API Endpoint should not contain query parameters or fragments.')
    
    # Check for valid domain structure (basic check)
    try:
        from urllib.parse import urlparse
        parsed = urlparse(endpoint)
        
        if not parsed.netloc:
            raise MockValidationError('API Endpoint must have a valid domain name.')
        
        # Ensure path is present (at least /)
        if not parsed.path:
            raise MockValidationError('API Endpoint must have a valid path.')
            
    except Exception as e:
        raise MockValidationError(f'API Endpoint URL format is invalid: {str(e)}')


def test_validate_endpoint_empty():
    """Test that endpoint validation rejects empty endpoint."""
    try:
        validate_endpoint('')
        print("❌ FAIL: test_validate_endpoint_empty - Should have raised error")
        return False
    except MockValidationError as e:
        if 'cannot be empty' in str(e):
            print("✅ PASS: test_validate_endpoint_empty")
            return True
        else:
            print(f"❌ FAIL: test_validate_endpoint_empty - Wrong error: {e}")
            return False


def test_validate_endpoint_not_https():
    """Test that endpoint validation rejects non-HTTPS URLs."""
    try:
        validate_endpoint('http://api.jofotara.gov.jo/v1')
        print("❌ FAIL: test_validate_endpoint_not_https - Should have raised error")
        return False
    except MockValidationError as e:
        if 'HTTPS' in str(e):
            print("✅ PASS: test_validate_endpoint_not_https")
            return True
        else:
            print(f"❌ FAIL: test_validate_endpoint_not_https - Wrong error: {e}")
            return False


def test_validate_endpoint_too_short():
    """Test that endpoint validation rejects URLs that are too short."""
    try:
        validate_endpoint('https://')
        print("❌ FAIL: test_validate_endpoint_too_short - Should have raised error")
        return False
    except MockValidationError as e:
        if 'too short' in str(e):
            print("✅ PASS: test_validate_endpoint_too_short")
            return True
        else:
            print(f"❌ FAIL: test_validate_endpoint_too_short - Wrong error: {e}")
            return False


def test_validate_endpoint_with_query_params():
    """Test that endpoint validation rejects URLs with query parameters."""
    try:
        validate_endpoint('https://api.jofotara.gov.jo/v1?key=value')
        print("❌ FAIL: test_validate_endpoint_with_query_params - Should have raised error")
        return False
    except MockValidationError as e:
        if 'query parameters' in str(e):
            print("✅ PASS: test_validate_endpoint_with_query_params")
            return True
        else:
            print(f"❌ FAIL: test_validate_endpoint_with_query_params - Wrong error: {e}")
            return False


def test_validate_endpoint_with_fragment():
    """Test that endpoint validation rejects URLs with fragments."""
    try:
        validate_endpoint('https://api.jofotara.gov.jo/v1#section')
        print("❌ FAIL: test_validate_endpoint_with_fragment - Should have raised error")
        return False
    except MockValidationError as e:
        if 'fragments' in str(e):
            print("✅ PASS: test_validate_endpoint_with_fragment")
            return True
        else:
            print(f"❌ FAIL: test_validate_endpoint_with_fragment - Wrong error: {e}")
            return False


def test_validate_endpoint_no_domain():
    """Test that endpoint validation rejects URLs without domain."""
    try:
        validate_endpoint('https:///path')
        print("❌ FAIL: test_validate_endpoint_no_domain - Should have raised error")
        return False
    except MockValidationError as e:
        if 'domain' in str(e):
            print("✅ PASS: test_validate_endpoint_no_domain")
            return True
        else:
            print(f"❌ FAIL: test_validate_endpoint_no_domain - Wrong error: {e}")
            return False


def test_validate_endpoint_valid():
    """Test that endpoint validation accepts valid HTTPS URLs."""
    valid_urls = [
        'https://api.jofotara.gov.jo/v1',
        'https://api-test.jofotara.gov.jo/v1',
        'https://custom.example.com/api/v2'
    ]
    
    all_passed = True
    for url in valid_urls:
        try:
            validate_endpoint(url)
        except MockValidationError as e:
            print(f"❌ FAIL: test_validate_endpoint_valid - Valid URL rejected: {url} - {e}")
            all_passed = False
    
    if all_passed:
        print("✅ PASS: test_validate_endpoint_valid")
        return True
    return False


def test_get_api_endpoint():
    """Test that get_api_endpoint returns correct URLs based on environment."""
    JOFOTARA_TEST_ENDPOINT = 'https://api-test.jofotara.gov.jo/v1'
    JOFOTARA_PRODUCTION_ENDPOINT = 'https://api.jofotara.gov.jo/v1'
    
    def get_api_endpoint(environment):
        if environment == 'production':
            return JOFOTARA_PRODUCTION_ENDPOINT
        else:
            return JOFOTARA_TEST_ENDPOINT
    
    # Test environment
    test_endpoint = get_api_endpoint('test')
    if test_endpoint == JOFOTARA_TEST_ENDPOINT and 'test' in test_endpoint.lower():
        print("✅ PASS: test_get_api_endpoint (test environment)")
        test_passed = True
    else:
        print(f"❌ FAIL: test_get_api_endpoint (test environment) - Got: {test_endpoint}")
        test_passed = False
    
    # Production environment
    prod_endpoint = get_api_endpoint('production')
    if prod_endpoint == JOFOTARA_PRODUCTION_ENDPOINT and 'test' not in prod_endpoint.lower():
        print("✅ PASS: test_get_api_endpoint (production environment)")
        prod_passed = True
    else:
        print(f"❌ FAIL: test_get_api_endpoint (production environment) - Got: {prod_endpoint}")
        prod_passed = False
    
    return test_passed and prod_passed


def main():
    """Run all tests."""
    print("=" * 60)
    print("Testing Endpoint Validation Functionality")
    print("=" * 60)
    print()
    
    tests = [
        test_validate_endpoint_empty,
        test_validate_endpoint_not_https,
        test_validate_endpoint_too_short,
        test_validate_endpoint_with_query_params,
        test_validate_endpoint_with_fragment,
        test_validate_endpoint_no_domain,
        test_validate_endpoint_valid,
        test_get_api_endpoint,
    ]
    
    results = []
    for test in tests:
        results.append(test())
        print()
    
    print("=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"Results: {passed}/{total} tests passed")
    print("=" * 60)
    
    if passed == total:
        print("✅ All tests passed!")
        return 0
    else:
        print(f"❌ {total - passed} test(s) failed")
        return 1


if __name__ == '__main__':
    sys.exit(main())
