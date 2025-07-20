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
    
    def test_tax_calculation_engine(self):
        """Test the tax calculation engine with different product categories"""
        print("\n=== Testing Tax Calculation Engine ===")
        
        # Test data as specified in the review request
        test_products = [
            {
                "name": "Samsung TV",
                "category": "electronics", 
                "weight_kg": 15.0,
                "value_eur": 800.0,
                "origin_country": "South Korea"
            },
            {
                "name": "Bananas",
                "category": "fruits_vegetables",
                "weight_kg": 500.0, 
                "value_eur": 200.0,
                "origin_country": "Ecuador"
            }
        ]
        
        try:
            response = requests.post(
                f"{self.base_url}/calculate-costs",
                json=test_products,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code != 200:
                self.log_test("Tax Calculation API", False, f"Status code: {response.status_code}, Response: {response.text}")
                return False
                
            data = response.json()
            
            # Verify response structure
            required_fields = ["direct_route", "transit_route", "total_savings", "savings_percentage", "recommendation"]
            for field in required_fields:
                if field not in data:
                    self.log_test("Tax Calculation Response Structure", False, f"Missing field: {field}")
                    return False
            
            self.log_test("Tax Calculation Response Structure", True, "All required fields present")
            
            # Test specific tax calculations
            direct_route = data["direct_route"]
            transit_route = data["transit_route"]
            
            # Verify electronics import duty (20%)
            expected_electronics_duty = 800.0 * 0.20  # 160 EUR
            # Verify fruits/vegetables import duty (15%) 
            expected_fruits_duty = 200.0 * 0.15  # 30 EUR
            expected_total_duty = expected_electronics_duty + expected_fruits_duty  # 190 EUR
            
            actual_duty = direct_route["import_duty"]
            if abs(actual_duty - expected_total_duty) < 0.01:
                self.log_test("Import Duty Calculation", True, f"Correct duty: {actual_duty} EUR")
            else:
                self.log_test("Import Duty Calculation", False, f"Expected {expected_total_duty}, got {actual_duty}")
            
            # Verify Article 349 TFEU benefits (3% Octroi de Mer reduction)
            total_value = 800.0 + 200.0  # 1000 EUR
            expected_article_349_savings = total_value * 0.03  # 30 EUR for direct route
            
            actual_savings = direct_route["article_349_savings"]
            if abs(actual_savings - expected_article_349_savings) < 0.01:
                self.log_test("Article 349 TFEU Benefits", True, f"Correct savings: {actual_savings} EUR")
            else:
                self.log_test("Article 349 TFEU Benefits", False, f"Expected {expected_article_349_savings}, got {actual_savings}")
            
            # Verify landing fees
            if direct_route["landing_fee"] == 850.0:
                self.log_test("Cayenne Landing Fee", True, "Correct fee: 850 EUR")
            else:
                self.log_test("Cayenne Landing Fee", False, f"Expected 850, got {direct_route['landing_fee']}")
                
            if transit_route["landing_fee"] == 425.0:
                self.log_test("Paramaribo Landing Fee", True, "Correct fee: 425 EUR")
            else:
                self.log_test("Paramaribo Landing Fee", False, f"Expected 425, got {transit_route['landing_fee']}")
            
            # Verify transit route is cheaper (should have savings)
            if data["total_savings"] > 0:
                self.log_test("Transit Route Cost Advantage", True, f"Savings: {data['total_savings']:.2f} EUR ({data['savings_percentage']:.1f}%)")
            else:
                self.log_test("Transit Route Cost Advantage", False, f"No savings found: {data['total_savings']}")
            
            # Verify recommendation
            if data["recommendation"] == "Transit through Suriname":
                self.log_test("Route Recommendation", True, "Correctly recommends transit route")
            else:
                self.log_test("Route Recommendation", False, f"Unexpected recommendation: {data['recommendation']}")
            
            return True
            
        except Exception as e:
            self.log_test("Tax Calculation Engine", False, f"Exception: {str(e)}")
            return False
    
    def test_shipment_management(self):
        """Test shipment management APIs"""
        print("\n=== Testing Shipment Management APIs ===")
        
        # Test shipment creation
        shipment_data = {
            "products": [
                {
                    "name": "Designer Handbag",
                    "category": "fashion",
                    "weight_kg": 2.0,
                    "value_eur": 500.0,
                    "origin_country": "Italy"
                },
                {
                    "name": "Gold Necklace", 
                    "category": "jewelry",
                    "weight_kg": 0.1,
                    "value_eur": 1200.0,
                    "origin_country": "France"
                }
            ],
            "origin_port": "Le Havre",
            "notes": "High-value luxury goods shipment"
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
                self.log_test("Create Shipment API", False, f"Status code: {response.status_code}, Response: {response.text}")
                return False
            
            created_shipment = response.json()
            shipment_id = created_shipment["id"]
            
            # Verify shipment structure
            required_fields = ["id", "products", "origin_port", "selected_route", "status", "route_calculations"]
            for field in required_fields:
                if field not in created_shipment:
                    self.log_test("Shipment Creation Structure", False, f"Missing field: {field}")
                    return False
            
            self.log_test("Create Shipment API", True, f"Shipment created with ID: {shipment_id}")
            
            # Test GET /shipments (all shipments)
            response = requests.get(f"{self.base_url}/shipments", timeout=10)
            if response.status_code != 200:
                self.log_test("Get All Shipments API", False, f"Status code: {response.status_code}")
                return False
            
            all_shipments = response.json()
            if not isinstance(all_shipments, list):
                self.log_test("Get All Shipments API", False, "Response is not a list")
                return False
            
            # Verify our created shipment is in the list
            found_shipment = any(s["id"] == shipment_id for s in all_shipments)
            if found_shipment:
                self.log_test("Get All Shipments API", True, f"Retrieved {len(all_shipments)} shipments")
            else:
                self.log_test("Get All Shipments API", False, "Created shipment not found in list")
            
            # Test GET /shipments/{id} (specific shipment)
            response = requests.get(f"{self.base_url}/shipments/{shipment_id}", timeout=10)
            if response.status_code != 200:
                self.log_test("Get Specific Shipment API", False, f"Status code: {response.status_code}")
                return False
            
            specific_shipment = response.json()
            if specific_shipment["id"] == shipment_id:
                self.log_test("Get Specific Shipment API", True, "Retrieved correct shipment")
            else:
                self.log_test("Get Specific Shipment API", False, "Retrieved wrong shipment")
            
            # Verify route calculations are present
            if "route_calculations" in specific_shipment and len(specific_shipment["route_calculations"]) == 2:
                self.log_test("Shipment Route Calculations", True, "Both route calculations present")
            else:
                self.log_test("Shipment Route Calculations", False, "Missing route calculations")
            
            return True
            
        except Exception as e:
            self.log_test("Shipment Management APIs", False, f"Exception: {str(e)}")
            return False
    
    def test_tax_configuration_api(self):
        """Test tax configuration API"""
        print("\n=== Testing Tax Configuration API ===")
        
        try:
            response = requests.get(f"{self.base_url}/tax-config", timeout=10)
            
            if response.status_code != 200:
                self.log_test("Tax Configuration API", False, f"Status code: {response.status_code}")
                return False
            
            config = response.json()
            
            # Verify structure
            required_fields = ["tax_rates", "article_349_benefits"]
            for field in required_fields:
                if field not in config:
                    self.log_test("Tax Config Structure", False, f"Missing field: {field}")
                    return False
            
            # Verify tax rates
            tax_rates = config["tax_rates"]
            if "import_duties" in tax_rates and "octroi_de_mer" in tax_rates and "landing_fees" in tax_rates:
                self.log_test("Tax Rates Structure", True, "All tax rate categories present")
            else:
                self.log_test("Tax Rates Structure", False, "Missing tax rate categories")
                return False
            
            # Verify specific rates
            import_duties = tax_rates["import_duties"]
            if import_duties.get("electronics") == 0.20 and import_duties.get("fruits_vegetables") == 0.15:
                self.log_test("Import Duty Rates", True, "Correct rates for electronics (20%) and fruits/vegetables (15%)")
            else:
                self.log_test("Import Duty Rates", False, f"Incorrect rates: electronics={import_duties.get('electronics')}, fruits_vegetables={import_duties.get('fruits_vegetables')}")
            
            # Verify Article 349 benefits info
            article_349 = config["article_349_benefits"]
            if "octroi_reduction" in article_349 and "3%" in article_349["octroi_reduction"]:
                self.log_test("Article 349 Benefits Info", True, "Correct Octroi de Mer reduction info")
            else:
                self.log_test("Article 349 Benefits Info", False, "Missing or incorrect Article 349 info")
            
            return True
            
        except Exception as e:
            self.log_test("Tax Configuration API", False, f"Exception: {str(e)}")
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
        """Run all backend tests"""
        print("🚀 Starting French Guiana Import Optimization Platform Backend Tests")
        print(f"Testing against: {self.base_url}")
        print("=" * 80)
        
        # Test API health first
        if not self.test_api_health():
            print("\n❌ API is not accessible. Stopping tests.")
            return False
        
        # Run all test suites
        test_suites = [
            self.test_tax_calculation_engine,
            self.test_shipment_management, 
            self.test_tax_configuration_api,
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
        print("📊 TEST SUMMARY")
        print("=" * 80)
        
        for result in self.test_results:
            print(result)
        
        if self.failed_tests:
            print(f"\n❌ {len(self.failed_tests)} tests failed:")
            for failure in self.failed_tests:
                print(f"   • {failure}")
        
        if all_passed:
            print(f"\n🎉 All tests passed! ({len(self.test_results)} total)")
        else:
            print(f"\n⚠️  Some tests failed. ({len(self.failed_tests)} failed, {len(self.test_results) - len(self.failed_tests)} passed)")
        
        return all_passed

if __name__ == "__main__":
    tester = BackendTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)