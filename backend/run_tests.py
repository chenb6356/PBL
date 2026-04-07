"""
Test Runner Script

This script runs all tests including property-based tests.

Usage:
    python run_tests.py                    # Run all tests
    python run_tests.py -k password        # Run tests matching 'password'
    python run_tests.py -v                 # Verbose output
    python run_tests.py --pbt              # Run only property-based tests
"""

import sys
import pytest

if __name__ == '__main__':
    args = sys.argv[1:]
    
    # Default pytest arguments
    default_args = [
        'tests/',
        '-v',
        '--tb=short',
        '--strict-markers'
    ]
    
    # Check for --pbt flag to run only property-based tests
    if '--pbt' in args:
        args.remove('--pbt')
        default_args.extend(['-k', 'property'])
    
    # Combine default args with user args
    all_args = default_args + args
    
    # Run pytest
    exit_code = pytest.main(all_args)
    sys.exit(exit_code)
