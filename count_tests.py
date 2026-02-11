#!/usr/bin/env python3
import sys
sys.path.insert(0, 'l10n_jo_edi_jofotara')

from tests.test_jofotara_validator import TestJoFotaraValidator
import unittest

suite = unittest.TestLoader().loadTestsFromTestCase(TestJoFotaraValidator)
print(f'Total test methods: {suite.countTestCases()}')
print('\nTest methods:')
for test in suite:
    print(f'  - {test._testMethodName}')
