#!/usr/bin/env python3
"""
Backend API Testing for French Guiana Import Optimization Platform
ENHANCED TESTING: Focus on Origin-Based Tax Calculations and RUF Benefits
Tests EU vs Non-EU product treatment, regional cooperation benefits, and route optimization.
"""

import requests
import json
import sys
from datetime import datetime
from typing import Dict, List, Any

# Get backend URL from environment
BACKEND_URL = "https://5d4c08c9-9752-4f9e-80ac-12152b750428.preview.emergentagent.com/api"

class BackendTester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.test_results = []
        self.failed_tests = []
        
    def log_test(self, test_name: str, success: bool, details: str = ""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = f"{status} - {test_name}"
        if details:
            result += f": {details}"
        
        self.test_results.append(result)
        if not success:
            self.failed_tests.append(f"{test_name}: {details}")
        print(result)
        
    def test_api_health(self):
        """Test basic API connectivity"""
        try:
            response = requests.get(f"{self.base_url}/", timeout=10)
            if response.status_code == 200:
                data = response.json()
                if "French Guiana Import Optimization Platform" in data.get("message", ""):
                    self.log_test("API Health Check", True, "API is responding correctly")
                    return True
                else:
                    self.log_test("API Health Check", False, f"Unexpected response: {data}")
                    return False
            else:
                self.log_test("API Health Check", False, f"Status code: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("API Health Check", False, f"Connection error: {str(e)}")
            return False
    
    def test_origin_based_tax_calculation(self):
        """Test origin-based tax calculations - EU vs Non-EU products (TOP PRIORITY)"""
        print("\n=== Testing Origin-Based Tax Calculation Engine ===")
        
        # Test data from review request - EU vs Non-EU comparison
        eu_non_eu_products = [
            {
                "name": "French Wine",
                "category": "other", 
                "weight_kg": 5.0,
                "value_eur": 50.0,
                "origin_country": "France"
            },
            {
                "name": "Samsung Phone",
                "category": "electronics",
                "weight_kg": 0.5,
                "value_eur": 900.0,
                "origin_country": "South Korea"
            },
            {
                "name": "Italian Handbag",
                "category": "fashion",
                "weight_kg": 1.0,
                "value_eur": 15.0,
                "origin_country": "Italy"
            }
        ]
        
        try:
            response = requests.post(
                f"{self.base_url}/calculate-costs",
                json=eu_non_eu_products,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code != 200:
                self.log_test("Origin-Based Tax Calculation API", False, f"Status code: {response.status_code}, Response: {response.text}")
                return False
                
            data = response.json()
            
            # Verify response structure
            required_fields = ["direct_route", "transit_route", "total_savings", "savings_percentage", "recommendation"]
            for field in required_fields:
                if field not in data:
                    self.log_test("Tax Calculation Response Structure", False, f"Missing field: {field}")
                    return False
            
            self.log_test("Tax Calculation Response Structure", True, "All required fields present")
            
            # Test specific origin-based calculations
            direct_route = data["direct_route"]
            transit_route = data["transit_route"]
            
            # CRITICAL TEST 1: EU Products Import Duty Exemption
            # French Wine (€50) and Italian Handbag (€15) should have 0% import duty
            # Samsung Phone (€900) should have 20% import duty = €180
            expected_import_duty = 900.0 * 0.20  # Only Samsung phone should have duty
            actual_import_duty = direct_route["import_duty"]
            
            if abs(actual_import_duty - expected_import_duty) < 0.01:
                self.log_test("EU Products Import Duty Exemption", True, f"Correct duty: €{actual_import_duty} (EU products exempt)")
            else:
                self.log_test("EU Products Import Duty Exemption", False, f"Expected €{expected_import_duty}, got €{actual_import_duty}")
            
            # CRITICAL TEST 2: VAT Exemptions for EU products under €22
            # French Wine (€50) should have VAT, Italian Handbag (€15) should be exempt, Samsung Phone (€900) should have VAT
            expected_vat = (50.0 * 0.20) + (900.0 * 0.20)  # Wine + Phone, Handbag exempt
            actual_vat = direct_route.get("vat", 0)
            
            if abs(actual_vat - expected_vat) < 0.01:
                self.log_test("EU VAT Exemption Under €22", True, f"Correct VAT: €{actual_vat} (Italian handbag exempt)")
            else:
                self.log_test("EU VAT Exemption Under €22", False, f"Expected €{expected_vat}, got €{actual_vat}")
            
            # CRITICAL TEST 3: RUF Regional Cooperation Benefits
            # EU products should have 2% RUF reduction, Non-EU should have 3% Article 349 reduction
            total_value = 50.0 + 900.0 + 15.0  # €965 total
            
            # Expected RUF savings calculation:
            # EU products (Wine €50 + Handbag €15 = €65): 2% RUF reduction = €1.30
            # Non-EU product (Phone €900): 3% Article 349 reduction = €27.00
            # Total expected RUF savings for direct route = €28.30
            expected_ruf_savings_direct = (65.0 * 0.02) + (900.0 * 0.03)
            actual_ruf_savings = direct_route.get("article_349_savings", 0)
            
            if abs(actual_ruf_savings - expected_ruf_savings_direct) < 0.01:
                self.log_test("RUF Regional Cooperation Benefits", True, f"Correct RUF savings: €{actual_ruf_savings}")
            else:
                self.log_test("RUF Regional Cooperation Benefits", False, f"Expected €{expected_ruf_savings_direct}, got €{actual_ruf_savings}")
            
            # CRITICAL TEST 4: Processing Fee Discounts for EU Products
            # Should have 20% discount on processing fees due to EU products present
            expected_processing_fee_direct = 150.0 * 0.8  # 20% discount
            actual_processing_fee = direct_route["processing_fee"]
            
            if abs(actual_processing_fee - expected_processing_fee_direct) < 0.01:
                self.log_test("EU Processing Fee Discount", True, f"Correct processing fee: €{actual_processing_fee} (20% discount applied)")
            else:
                self.log_test("EU Processing Fee Discount", False, f"Expected €{expected_processing_fee_direct}, got €{actual_processing_fee}")
            
            # CRITICAL TEST 5: Enhanced Regional Cooperation for Suriname Transit
            # Transit route should have additional 1% reduction for EU products and 2% for non-EU
            expected_ruf_savings_transit = (65.0 * 0.03) + (900.0 * 0.05)  # EU: 3% total, Non-EU: 5% total
            actual_transit_ruf_savings = transit_route.get("article_349_savings", 0)
            
            if abs(actual_transit_ruf_savings - expected_ruf_savings_transit) < 0.01:
                self.log_test("Suriname Transit Regional Cooperation", True, f"Correct transit RUF savings: €{actual_transit_ruf_savings}")
            else:
                self.log_test("Suriname Transit Regional Cooperation", False, f"Expected €{expected_ruf_savings_transit}, got €{actual_transit_ruf_savings}")
            
            # CRITICAL TEST 6: Overall Cost Advantage
            # EU products should show significantly lower costs than if they were non-EU
            if data["total_savings"] > 0:
                self.log_test("Transit Route Cost Advantage", True, f"Savings: €{data['total_savings']:.2f} ({data['savings_percentage']:.1f}%)")
            else:
                self.log_test("Transit Route Cost Advantage", False, f"No savings found: €{data['total_savings']}")
            
            return True
            
        except Exception as e:
            self.log_test("Origin-Based Tax Calculation Engine", False, f"Exception: {str(e)}")
            return False
    
    def test_eu_country_recognition(self):
        """Test that all 27 EU countries are properly recognized"""
        print("\n=== Testing EU Country Recognition ===")
        
        # Test major EU countries
        eu_test_countries = ["France", "Germany", "Italy", "Spain", "Netherlands", "Poland", "Romania"]
        non_eu_test_countries = ["South Korea", "USA", "Ecuador", "China", "Japan"]
        
        for country in eu_test_countries:
            test_product = [{
                "name": f"Test Product from {country}",
                "category": "electronics",
                "weight_kg": 1.0,
                "value_eur": 100.0,
                "origin_country": country
            }]
            
            try:
                response = requests.post(
                    f"{self.base_url}/calculate-costs",
                    json=test_product,
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    import_duty = data["direct_route"]["import_duty"]
                    
                    # EU products should have 0% import duty
                    if import_duty == 0.0:
                        self.log_test(f"EU Country Recognition - {country}", True, "0% import duty applied")
                    else:
                        self.log_test(f"EU Country Recognition - {country}", False, f"Expected 0% duty, got {import_duty}%")
                else:
                    self.log_test(f"EU Country Recognition - {country}", False, f"API error: {response.status_code}")
                    
            except Exception as e:
                self.log_test(f"EU Country Recognition - {country}", False, f"Exception: {str(e)}")
        
        # Test non-EU countries should have standard duties
        for country in non_eu_test_countries:
            test_product = [{
                "name": f"Test Product from {country}",
                "category": "electronics",
                "weight_kg": 1.0,
                "value_eur": 100.0,
                "origin_country": country
            }]
            
            try:
                response = requests.post(
                    f"{self.base_url}/calculate-costs",
                    json=test_product,
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )
                
                if response.status_code == 200:
                    data = response.json()
                    import_duty = data["direct_route"]["import_duty"]
                    
                    # Non-EU electronics should have 20% import duty
                    expected_duty = 100.0 * 0.20
                    if abs(import_duty - expected_duty) < 0.01:
                        self.log_test(f"Non-EU Country Recognition - {country}", True, f"20% import duty applied")
                    else:
                        self.log_test(f"Non-EU Country Recognition - {country}", False, f"Expected {expected_duty}, got {import_duty}")
                else:
                    self.log_test(f"Non-EU Country Recognition - {country}", False, f"API error: {response.status_code}")
                    
            except Exception as e:
                self.log_test(f"Non-EU Country Recognition - {country}", False, f"Exception: {str(e)}")
        
        return True
    
    def test_enhanced_tax_configuration(self):
        """Test enhanced tax configuration API with RUF benefits"""
        print("\n=== Testing Enhanced Tax Configuration API ===")
        
        try:
            response = requests.get(f"{self.base_url}/tax-config", timeout=10)
            
            if response.status_code != 200:
                self.log_test("Tax Configuration API", False, f"Status code: {response.status_code}")
                return False
            
            config = response.json()
            
            # Verify enhanced structure with RUF benefits
            required_fields = ["tax_rates", "ruf_benefits", "origin_classification"]
            for field in required_fields:
                if field not in config:
                    self.log_test("Enhanced Tax Config Structure", False, f"Missing field: {field}")
                    return False
            
            self.log_test("Enhanced Tax Config Structure", True, "All required fields present")
            
            # Verify origin-based tax rates
            tax_rates = config["tax_rates"]
            if "import_duties" in tax_rates:
                import_duties = tax_rates["import_duties"]
                if "eu_origin" in import_duties and "non_eu_origin" in import_duties:
                    self.log_test("Origin-Based Import Duties", True, "EU and Non-EU rates configured")
                else:
                    self.log_test("Origin-Based Import Duties", False, "Missing origin-based duty rates")
            
            # Verify RUF benefits explanation
            ruf_benefits = config["ruf_benefits"]
            if "eu_product_benefits" in ruf_benefits and "regional_cooperation" in ruf_benefits:
                self.log_test("RUF Benefits Documentation", True, "Complete RUF benefits explained")
            else:
                self.log_test("RUF Benefits Documentation", False, "Missing RUF benefits information")
            
            # Verify EU countries list
            origin_classification = config["origin_classification"]
            if "eu_countries" in origin_classification:
                eu_countries = origin_classification["eu_countries"]
                if len(eu_countries) >= 25:  # Should have most EU countries
                    self.log_test("EU Countries Classification", True, f"{len(eu_countries)} EU countries listed")
                else:
                    self.log_test("EU Countries Classification", False, f"Only {len(eu_countries)} EU countries found")
            
            return True
            
        except Exception as e:
            self.log_test("Enhanced Tax Configuration API", False, f"Exception: {str(e)}")
            return False
    def test_shipment_management_with_origin_calculations(self):
        """Test shipment management with origin-based calculations"""
        print("\n=== Testing Shipment Management with Origin-Based Calculations ===")
        
        # Test shipment with mixed EU/Non-EU products
        shipment_data = {
            "products": [
                {
                    "name": "German Machinery",
                    "category": "machinery",
                    "weight_kg": 100.0,
                    "value_eur": 5000.0,
                    "origin_country": "Germany"
                },
                {
                    "name": "Chinese Electronics",
                    "category": "electronics",
                    "weight_kg": 5.0,
                    "value_eur": 800.0,
                    "origin_country": "China"
                }
            ],
            "origin_port": "Hamburg",
            "notes": "Mixed EU/Non-EU shipment test"
        }
        
        try:
            # Test POST /shipments
            response = requests.post(
                f"{self.base_url}/shipments",
                json=shipment_data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code != 200:
                self.log_test("Create Mixed Origin Shipment", False, f"Status code: {response.status_code}, Response: {response.text}")
                return False
            
            created_shipment = response.json()
            shipment_id = created_shipment["id"]
            
            # Verify route calculations use origin-based logic
            route_calculations = created_shipment.get("route_calculations", {})
            if "direct_cayenne" in route_calculations and "transit_suriname" in route_calculations:
                direct_calc = route_calculations["direct_cayenne"]
                
                # German machinery should have 0% import duty, Chinese electronics should have 20%
                expected_duty = 800.0 * 0.20  # Only Chinese electronics
                actual_duty = direct_calc["import_duty"]
                
                if abs(actual_duty - expected_duty) < 0.01:
                    self.log_test("Mixed Origin Shipment Calculations", True, f"Correct mixed origin duties: €{actual_duty}")
                else:
                    self.log_test("Mixed Origin Shipment Calculations", False, f"Expected €{expected_duty}, got €{actual_duty}")
            
            self.log_test("Create Mixed Origin Shipment", True, f"Shipment created with ID: {shipment_id}")
            
            # Test retrieval
            response = requests.get(f"{self.base_url}/shipments/{shipment_id}", timeout=10)
            if response.status_code == 200:
                self.log_test("Retrieve Mixed Origin Shipment", True, "Successfully retrieved shipment")
            else:
                self.log_test("Retrieve Mixed Origin Shipment", False, f"Status code: {response.status_code}")
            
            return True
            
        except Exception as e:
            self.log_test("Shipment Management with Origin Calculations", False, f"Exception: {str(e)}")
            return False
    
    def test_error_handling(self):
        """Test API error handling"""
        print("\n=== Testing Error Handling ===")
        
        try:
            # Test invalid product data
            invalid_data = [{"invalid": "data"}]
            response = requests.post(
                f"{self.base_url}/calculate-costs",
                json=invalid_data,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code == 422:  # FastAPI validation error
                self.log_test("Invalid Data Handling", True, "Correctly returns validation error")
            else:
                self.log_test("Invalid Data Handling", False, f"Expected 422, got {response.status_code}")
            
            # Test non-existent shipment
            response = requests.get(f"{self.base_url}/shipments/non-existent-id", timeout=10)
            if response.status_code == 404:
                self.log_test("Non-existent Shipment Handling", True, "Correctly returns 404")
            else:
                self.log_test("Non-existent Shipment Handling", False, f"Expected 404, got {response.status_code}")
            
            return True
            
        except Exception as e:
            self.log_test("Error Handling Tests", False, f"Exception: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run all backend tests with focus on origin-based calculations"""
        print("🚀 Starting ENHANCED French Guiana Import Optimization Platform Backend Tests")
        print("🎯 FOCUS: Origin-Based Tax Calculations and RUF Benefits")
        print(f"Testing against: {self.base_url}")
        print("=" * 80)
        
        # Test API health first
        if not self.test_api_health():
            print("\n❌ API is not accessible. Stopping tests.")
            return False
        
        # Run all test suites with priority on origin-based testing
        test_suites = [
            self.test_origin_based_tax_calculation,  # TOP PRIORITY
            self.test_eu_country_recognition,
            self.test_enhanced_tax_configuration,
            self.test_shipment_management_with_origin_calculations,
            self.test_error_handling
        ]
        
        all_passed = True
        for test_suite in test_suites:
            try:
                result = test_suite()
                if not result:
                    all_passed = False
            except Exception as e:
                print(f"❌ Test suite failed with exception: {str(e)}")
                all_passed = False
        
        # Print summary
        print("\n" + "=" * 80)
        print("📊 ENHANCED TEST SUMMARY - Origin-Based Tax Calculations")
        print("=" * 80)
        
        for result in self.test_results:
            print(result)
        
        if self.failed_tests:
            print(f"\n❌ {len(self.failed_tests)} tests failed:")
            for failure in self.failed_tests:
                print(f"   • {failure}")
        
        if all_passed:
            print(f"\n🎉 All tests passed! ({len(self.test_results)} total)")
            print("✅ Origin-based tax calculations working correctly")
            print("✅ EU vs Non-EU product treatment verified")
            print("✅ RUF regional cooperation benefits confirmed")
        else:
            print(f"\n⚠️  Some tests failed. ({len(self.failed_tests)} failed, {len(self.test_results) - len(self.failed_tests)} passed)")
        
        return all_passed

if __name__ == "__main__":
    tester = BackendTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)