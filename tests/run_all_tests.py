"""
Comprehensive test runner for the EASY-Spec library.
Supports running different test categories and provides detailed reporting.
"""

import os
import sys
import time
import unittest
from pathlib import Path
from typing import List, Optional, Dict, Any

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from easy_spec.core import Core


class TestRunner:
    """Comprehensive test runner with support for different test categories."""
    
    def __init__(self) -> None:
        self.test_root = Path(__file__).parent
        self.results: Dict[str, Any] = {}
        
    def discover_tests(self, category: str = "all") -> List[str]:
        """Discover tests in the specified category."""
        test_files = []
        
        if category in ["all", "unit"]:
            unit_dir = self.test_root / "unit"
            if unit_dir.exists():
                test_files.extend([str(f) for f in unit_dir.glob("test_*.py")])
        
        if category in ["all", "integration", "device"]:
            device_dir = self.test_root / "integration" / "device"
            if device_dir.exists():
                test_files.extend([str(f) for f in device_dir.glob("test_*.py")])
        
        if category in ["all", "integration", "mock"]:
            mock_dir = self.test_root / "integration" / "mock"
            if mock_dir.exists():
                test_files.extend([str(f) for f in mock_dir.glob("test_*.py")])
        
        if category in ["all", "e2e"]:
            e2e_dir = self.test_root / "e2e"
            if e2e_dir.exists():
                test_files.extend([str(f) for f in e2e_dir.glob("test_*.py")])
        
        return test_files
    
    def run_tests(self, category: str = "all", verbose: bool = True) -> Dict[str, Any]:
        """Run tests in the specified category."""
        print(f"\n🧪 Running {category.upper()} tests...")
        print("=" * 60)
        
        start_time = time.time()
        test_files = self.discover_tests(category)
        
        if not test_files:
            print(f"❌ No test files found for category: {category}")
            return {"success": False, "tests_run": 0, "errors": 1}
        
        print(f"📁 Found {len(test_files)} test file(s):")
        for test_file in test_files:
            print(f"   📄 {Path(test_file).name}")
        
        # Run tests using unittest
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        
        for test_file in test_files:
            try:
                tests = loader.discover(
                    start_dir=str(Path(test_file).parent),
                    pattern=Path(test_file).name,
                    top_level_dir=str(self.test_root.parent)
                )
                suite.addTests(tests)
            except Exception as e:
                print(f"❌ Error loading tests from {test_file}: {e}")
                continue
        
        # Run tests
        runner = unittest.TextTestRunner(verbosity=2 if verbose else 1)
        result = runner.run(suite)
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Compile results
        results = {
            "category": category,
            "success": result.wasSuccessful(),
            "tests_run": result.testsRun,
            "errors": len(result.errors),
            "failures": len(result.failures),
            "skipped": len(result.skipped) if hasattr(result, 'skipped') else 0,
            "duration": duration,
            "test_files": test_files
        }
        
        self._print_summary(results)
        return results
    
    def _print_summary(self, results: Dict[str, Any]) -> None:
        """Print test results summary."""
        print("\n" + "=" * 60)
        print(f"📊 {results['category'].upper()} TEST SUMMARY")
        print("=" * 60)
        print(f"✅ Tests Run: {results['tests_run']}")
        print(f"❌ Errors: {results['errors']}")
        print(f"⚠️  Failures: {results['failures']}")
        print(f"⏭️  Skipped: {results['skipped']}")
        print(f"⏱️  Duration: {results['duration']:.2f}s")
        print(f"🎯 Success: {'✅ PASSED' if results['success'] else '❌ FAILED'}")
        print("=" * 60)
    
    def run_all_categories(self) -> Dict[str, Any]:
        """Run all test categories and provide comprehensive summary."""
        print("🚀 COMPREHENSIVE TEST SUITE")
        print("=" * 60)
        
        categories = ["unit", "integration"]
        all_results = {}
        total_tests = 0
        total_errors = 0
        total_failures = 0
        total_duration = 0
        
        for category in categories:
            try:
                results = self.run_tests(category, verbose=False)
                all_results[category] = results
                
                total_tests += results['tests_run']
                total_errors += results['errors']
                total_failures += results['failures']
                total_duration += results['duration']
                
            except Exception as e:
                print(f"❌ Error running {category} tests: {e}")
                all_results[category] = {
                    "success": False,
                    "tests_run": 0,
                    "errors": 1,
                    "failures": 0,
                    "duration": 0
                }
        
        # Overall summary
        overall_success = all(
            results.get("success", False) 
            for results in all_results.values()
        )
        
        overall_results = {
            "success": overall_success,
            "tests_run": total_tests,
            "errors": total_errors,
            "failures": total_failures,
            "duration": total_duration,
            "categories": all_results
        }
        
        self._print_overall_summary(overall_results)
        return overall_results
    
    def _print_overall_summary(self, results: Dict[str, Any]) -> None:
        """Print overall test results summary."""
        print("\n" + "🎯 OVERALL TEST RESULTS")
        print("=" * 60)
        print(f"✅ Total Tests: {results['tests_run']}")
        print(f"❌ Total Errors: {results['errors']}")
        print(f"⚠️  Total Failures: {results['failures']}")
        print(f"⏱️  Total Duration: {results['duration']:.2f}s")
        print(f"🎯 Overall Success: {'✅ PASSED' if results['success'] else '❌ FAILED'}")
        
        print("\n📊 Category Breakdown:")
        for category, cat_results in results['categories'].items():
            status = "✅" if cat_results.get('success', False) else "❌"
            print(f"   {status} {category.upper()}: {cat_results['tests_run']} tests, "
                  f"{cat_results['errors']} errors, {cat_results['failures']} failures")
        print("=" * 60)
    
    def check_device_availability(self) -> bool:
        """Check if devices are available for device-dependent tests."""
        try:
            core = Core()
            devices = core.find_all_spectrometers()
            available = len(devices) > 0
            
            print(f"\n🔍 Device Availability Check:")
            print(f"   📱 Devices Found: {len(devices)}")
            if devices:
                for i, device in enumerate(devices):
                    print(f"   📱 Device {i+1}: {device}")
            else:
                print("   ⚠️  No devices found - device-dependent tests will be skipped")
            
            return available
            
        except Exception as e:
            print(f"   ❌ Error checking device availability: {e}")
        return False


def main() -> None:
    """Main test runner entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Run EASY-Spec test suite")
    parser.add_argument(
        "--category", 
        choices=["unit", "integration", "device", "mock", "e2e", "all"],
        default="all",
        help="Test category to run"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output"
    )
    parser.add_argument(
        "--check-devices",
        action="store_true",
        help="Check device availability only"
    )
    
    args = parser.parse_args()
    
    runner = TestRunner()
    
    if args.check_devices:
        runner.check_device_availability()
        return
    
    if args.category == "all":
        results = runner.run_all_categories()
        exit_code = 0 if results["success"] else 1
    else:
        results = runner.run_tests(args.category, args.verbose)
        exit_code = 0 if results["success"] else 1

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
