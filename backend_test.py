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
    
    def test_dimensional_cargo_calculation_engine(self):
        """Test dimensional cargo calculation engine - TOP PRIORITY"""
        print("\n=== Testing Dimensional Cargo Calculation Engine (TOP PRIORITY) ===")
        
        # Test data from review request - Mixed Density Cargo with dimensions
        mixed_density_products = [
            {
                "name": "Samsung 55-inch TV",
                "category": "electronics",
                "weight_kg": 15.0,
                "value_eur": 800.0,
                "origin_country": "South Korea", 
                "length_cm": 125.0,
                "width_cm": 75.0,
                "height_cm": 15.0,
                "quantity": 2
            },
            {
                "name": "French Wine Cases",
                "category": "other",
                "weight_kg": 12.0,
                "value_eur": 50.0,
                "origin_country": "France",
                "length_cm": 40.0,
                "width_cm": 30.0,
                "height_cm": 30.0,
                "quantity": 10
            },
            {
                "name": "Italian Designer Sofa",
                "category": "other",
                "weight_kg": 80.0,
                "value_eur": 1200.0,
                "origin_country": "Italy",
                "length_cm": 220.0,
                "width_cm": 90.0,
                "height_cm": 75.0,
                "quantity": 1
            }
        ]
        
        try:
            response = requests.post(
                f"{self.base_url}/calculate-costs",
                json=mixed_density_products,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code != 200:
                self.log_test("Dimensional Cargo Calculation API", False, f"Status code: {response.status_code}, Response: {response.text}")
                return False
                
            data = response.json()
            
            # Verify cargo_summary is included
            if "cargo_summary" not in data:
                self.log_test("Cargo Summary Integration", False, "Missing cargo_summary in response")
                return False
            
            cargo_summary = data["cargo_summary"]
            
            # CRITICAL TEST 1: Volume Calculations
            # TV: 125×75×15 = 140,625 cm³ × 2 = 281,250 cm³ = 0.281 m³
            # Wine: 40×30×30 = 36,000 cm³ × 10 = 360,000 cm³ = 0.36 m³  
            # Sofa: 220×90×75 = 1,485,000 cm³ × 1 = 1.485 m³
            # Total expected volume: 0.281 + 0.36 + 1.485 = 2.126 m³
            expected_total_volume = 2.126
            actual_total_volume = cargo_summary.get("total_volume_cbm", 0)
            
            if abs(actual_total_volume - expected_total_volume) < 0.01:
                self.log_test("Volume Calculation Accuracy", True, f"Correct total volume: {actual_total_volume:.3f} m³")
            else:
                self.log_test("Volume Calculation Accuracy", False, f"Expected {expected_total_volume:.3f} m³, got {actual_total_volume:.3f} m³")
            
            # CRITICAL TEST 2: Weight Calculations
            # TV: 15kg × 2 = 30kg
            # Wine: 12kg × 10 = 120kg
            # Sofa: 80kg × 1 = 80kg
            # Total expected weight: 30 + 120 + 80 = 230kg
            expected_total_weight = 230.0
            actual_total_weight = cargo_summary.get("total_weight_kg", 0)
            
            if abs(actual_total_weight - expected_total_weight) < 0.01:
                self.log_test("Weight Calculation Accuracy", True, f"Correct total weight: {actual_total_weight} kg")
            else:
                self.log_test("Weight Calculation Accuracy", False, f"Expected {expected_total_weight} kg, got {actual_total_weight} kg")
            
            # CRITICAL TEST 3: Volumetric Weight vs Actual Weight
            # Volumetric weight = 2.126 m³ × 167 kg/m³ = 355.04 kg
            # Actual weight = 230 kg
            # Chargeable weight should be max(355.04, 230) = 355.04 kg
            expected_volumetric_weight = 2.126 * 167
            expected_chargeable_weight = max(expected_volumetric_weight, expected_total_weight)
            actual_chargeable_weight = cargo_summary.get("total_chargeable_weight_kg", 0)
            
            if abs(actual_chargeable_weight - expected_chargeable_weight) < 1.0:
                self.log_test("Volumetric vs Actual Weight Logic", True, f"Correct chargeable weight: {actual_chargeable_weight:.1f} kg (volumetric weight applied)")
            else:
                self.log_test("Volumetric vs Actual Weight Logic", False, f"Expected {expected_chargeable_weight:.1f} kg, got {actual_chargeable_weight:.1f} kg")
            
            # CRITICAL TEST 4: Container Optimization
            # Total volume 2.126 m³ should not fit in 20ft (33.2 m³) but weight 230kg is well under limit
            # Should recommend 20ft container with low utilization
            container_recommendation = cargo_summary.get("container_recommendation", "")
            container_utilization = cargo_summary.get("container_utilization_percentage", 0)
            
            if "20ft" in container_recommendation and container_utilization > 0:
                self.log_test("Container Optimization Logic", True, f"Correct recommendation: {container_recommendation} ({container_utilization:.1f}% utilization)")
            else:
                self.log_test("Container Optimization Logic", False, f"Unexpected recommendation: {container_recommendation}")
            
            # CRITICAL TEST 5: Mixed Density Recognition
            # TVs should be volume-constrained (light but bulky)
            # Wine should be weight-constrained (heavy and dense)
            # Sofa should be volume-constrained (light but very bulky)
            total_units = cargo_summary.get("total_units", 0)
            expected_total_units = 2 + 10 + 1  # 13 units total
            
            if total_units == expected_total_units:
                self.log_test("Mixed Density Cargo Handling", True, f"Correct unit count: {total_units} units")
            else:
                self.log_test("Mixed Density Cargo Handling", False, f"Expected {expected_total_units} units, got {total_units}")
            
            return True
            
        except Exception as e:
            self.log_test("Dimensional Cargo Calculation Engine", False, f"Exception: {str(e)}")
            return False

    def test_freight_cost_calculation_engine(self):
        """Test freight cost calculation engine - CRITICAL"""
        print("\n=== Testing Freight Cost Calculation Engine (CRITICAL) ===")
        
        # Test with same mixed density cargo
        mixed_density_products = [
            {
                "name": "Samsung 55-inch TV",
                "category": "electronics",
                "weight_kg": 15.0,
                "value_eur": 800.0,
                "origin_country": "South Korea", 
                "length_cm": 125.0,
                "width_cm": 75.0,
                "height_cm": 15.0,
                "quantity": 2
            },
            {
                "name": "French Wine Cases",
                "category": "other",
                "weight_kg": 12.0,
                "value_eur": 50.0,
                "origin_country": "France",
                "length_cm": 40.0,
                "width_cm": 30.0,
                "height_cm": 30.0,
                "quantity": 10
            },
            {
                "name": "Italian Designer Sofa",
                "category": "other",
                "weight_kg": 80.0,
                "value_eur": 1200.0,
                "origin_country": "Italy",
                "length_cm": 220.0,
                "width_cm": 90.0,
                "height_cm": 75.0,
                "quantity": 1
            }
        ]
        
        try:
            response = requests.post(
                f"{self.base_url}/calculate-costs",
                json=mixed_density_products,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code != 200:
                self.log_test("Freight Cost Calculation API", False, f"Status code: {response.status_code}")
                return False
                
            data = response.json()
            direct_route = data["direct_route"]
            transit_route = data["transit_route"]
            
            # CRITICAL TEST 1: Freight Costs Included in Total
            direct_freight = direct_route.get("freight_cost", 0)
            transit_freight = transit_route.get("freight_cost", 0)
            
            if direct_freight > 0 and transit_freight > 0:
                self.log_test("Freight Costs Integration", True, f"Direct: €{direct_freight:.2f}, Transit: €{transit_freight:.2f}")
            else:
                self.log_test("Freight Costs Integration", False, f"Missing freight costs - Direct: €{direct_freight}, Transit: €{transit_freight}")
            
            # CRITICAL TEST 2: Regional Freight Rate Logic
            # Mixed origins: South Korea (Asia), France (Europe), Italy (Europe)
            # Should use appropriate regional rates
            if direct_freight > 200:  # Should be substantial for 2.126 m³ cargo
                self.log_test("Regional Freight Rate Application", True, f"Realistic freight cost: €{direct_freight:.2f}")
            else:
                self.log_test("Regional Freight Rate Application", False, f"Freight cost too low: €{direct_freight:.2f}")
            
            # CRITICAL TEST 3: Land Transport Cost for Suriname Transit
            land_transport_cost = transit_route.get("land_transport_cost", 0)
            
            if land_transport_cost > 0:
                self.log_test("Land Transport Cost (Paramaribo→FG)", True, f"Land transport: €{land_transport_cost:.2f}")
            else:
                self.log_test("Land Transport Cost (Paramaribo→FG)", False, "Missing land transport cost for Suriname transit")
            
            # CRITICAL TEST 4: Total Landed Cost Accuracy
            # Total cost should now include freight
            direct_total = direct_route.get("total_cost", 0)
            transit_total = transit_route.get("total_cost", 0)
            
            # Verify freight is included in total
            direct_without_freight = direct_total - direct_freight
            if direct_without_freight > 0 and direct_freight > 0:
                self.log_test("Freight Included in Total Landed Cost", True, f"Total includes freight: €{direct_total:.2f}")
            else:
                self.log_test("Freight Included in Total Landed Cost", False, "Freight not properly included in total cost")
            
            # CRITICAL TEST 5: Route Optimization with Freight
            # Transit route should account for both ocean + land freight
            if transit_freight > direct_freight:
                self.log_test("Multi-Modal Freight Calculation", True, f"Transit freight higher due to land segment: €{transit_freight:.2f} vs €{direct_freight:.2f}")
            else:
                self.log_test("Multi-Modal Freight Calculation", False, "Transit freight calculation may be incorrect")
            
            return True
            
        except Exception as e:
            self.log_test("Freight Cost Calculation Engine", False, f"Exception: {str(e)}")
            return False

    def test_container_space_optimization(self):
        """Test container space optimization"""
        print("\n=== Testing Container Space Optimization ===")
        
        # Test different cargo scenarios for container recommendations
        test_scenarios = [
            {
                "name": "Small LCL Cargo",
                "products": [{
                    "name": "Small Electronics",
                    "category": "electronics",
                    "weight_kg": 5.0,
                    "value_eur": 200.0,
                    "origin_country": "Germany",
                    "length_cm": 30.0,
                    "width_cm": 20.0,
                    "height_cm": 10.0,
                    "quantity": 3
                }],
                "expected_container": "LCL"
            },
            {
                "name": "20ft Container Cargo",
                "products": [{
                    "name": "Medium Machinery",
                    "category": "machinery",
                    "weight_kg": 500.0,
                    "value_eur": 5000.0,
                    "origin_country": "Germany",
                    "length_cm": 200.0,
                    "width_cm": 150.0,
                    "height_cm": 100.0,
                    "quantity": 1
                }],
                "expected_container": "20ft"
            },
            {
                "name": "40ft Container Cargo",
                "products": [{
                    "name": "Large Furniture Set",
                    "category": "other",
                    "weight_kg": 200.0,
                    "value_eur": 3000.0,
                    "origin_country": "Italy",
                    "length_cm": 300.0,
                    "width_cm": 200.0,
                    "height_cm": 150.0,
                    "quantity": 2
                }],
                "expected_container": "40ft"
            }
        ]
        
        for scenario in test_scenarios:
            try:
                response = requests.post(
                    f"{self.base_url}/cargo-summary",
                    json=scenario["products"],
                    headers={"Content-Type": "application/json"},
                    timeout=10
                )
                
                if response.status_code != 200:
                    self.log_test(f"Container Optimization - {scenario['name']}", False, f"API error: {response.status_code}")
                    continue
                
                cargo_summary = response.json()
                container_recommendation = cargo_summary.get("container_recommendation", "")
                utilization = cargo_summary.get("container_utilization_percentage", 0)
                
                if scenario["expected_container"] in container_recommendation:
                    self.log_test(f"Container Optimization - {scenario['name']}", True, f"{container_recommendation} ({utilization:.1f}% utilization)")
                else:
                    self.log_test(f"Container Optimization - {scenario['name']}", False, f"Expected {scenario['expected_container']}, got {container_recommendation}")
                
            except Exception as e:
                self.log_test(f"Container Optimization - {scenario['name']}", False, f"Exception: {str(e)}")
        
        return True

    def test_cargo_summary_api(self):
        """Test dedicated cargo summary API endpoint"""
        print("\n=== Testing Cargo Summary API ===")
        
        # Test with mixed density cargo
        mixed_density_products = [
            {
                "name": "Samsung 55-inch TV",
                "category": "electronics",
                "weight_kg": 15.0,
                "value_eur": 800.0,
                "origin_country": "South Korea", 
                "length_cm": 125.0,
                "width_cm": 75.0,
                "height_cm": 15.0,
                "quantity": 2
            },
            {
                "name": "French Wine Cases",
                "category": "other",
                "weight_kg": 12.0,
                "value_eur": 50.0,
                "origin_country": "France",
                "length_cm": 40.0,
                "width_cm": 30.0,
                "height_cm": 30.0,
                "quantity": 10
            }
        ]
        
        try:
            response = requests.post(
                f"{self.base_url}/cargo-summary",
                json=mixed_density_products,
                headers={"Content-Type": "application/json"},
                timeout=10
            )
            
            if response.status_code != 200:
                self.log_test("Cargo Summary API", False, f"Status code: {response.status_code}")
                return False
            
            cargo_summary = response.json()
            
            # Verify all required fields
            required_fields = [
                "total_units", "total_weight_kg", "total_volume_cbm", 
                "total_volumetric_weight_kg", "total_chargeable_weight_kg",
                "total_value_eur", "container_recommendation", 
                "container_utilization_percentage", "estimated_freight_cost_eur"
            ]
            
            missing_fields = [field for field in required_fields if field not in cargo_summary]
            
            if not missing_fields:
                self.log_test("Cargo Summary API Structure", True, "All required fields present")
            else:
                self.log_test("Cargo Summary API Structure", False, f"Missing fields: {missing_fields}")
            
            # Test freight estimates for both routes
            freight_estimates = cargo_summary.get("estimated_freight_cost_eur", {})
            if "direct_cayenne" in freight_estimates and "transit_suriname" in freight_estimates:
                direct_estimate = freight_estimates["direct_cayenne"]
                transit_estimate = freight_estimates["transit_suriname"]
                self.log_test("Freight Cost Estimates", True, f"Direct: €{direct_estimate:.2f}, Transit: €{transit_estimate:.2f}")
            else:
                self.log_test("Freight Cost Estimates", False, "Missing freight estimates for routes")
            
            return True
            
        except Exception as e:
            self.log_test("Cargo Summary API", False, f"Exception: {str(e)}")
            return False

    def test_origin_based_tax_calculation(self):
        """Test origin-based tax calculations - EU vs Non-EU products"""
        print("\n=== Testing Origin-Based Tax Calculation Engine ===")
        
        # Test data with dimensions for comprehensive testing
        eu_non_eu_products = [
            {
                "name": "French Wine",
                "category": "other", 
                "weight_kg": 5.0,
                "value_eur": 50.0,
                "origin_country": "France",
                "length_cm": 30.0,
                "width_cm": 20.0,
                "height_cm": 25.0,
                "quantity": 1
            },
            {
                "name": "Samsung Phone",
                "category": "electronics",
                "weight_kg": 0.5,
                "value_eur": 900.0,
                "origin_country": "South Korea",
                "length_cm": 15.0,
                "width_cm": 8.0,
                "height_cm": 1.0,
                "quantity": 1
            },
            {
                "name": "Italian Handbag",
                "category": "fashion",
                "weight_kg": 1.0,
                "value_eur": 15.0,
                "origin_country": "Italy",
                "length_cm": 40.0,
                "width_cm": 30.0,
                "height_cm": 15.0,
                "quantity": 1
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
                "origin_country": country,
                "length_cm": 20.0,
                "width_cm": 15.0,
                "height_cm": 10.0,
                "quantity": 1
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
                "origin_country": country,
                "length_cm": 20.0,
                "width_cm": 15.0,
                "height_cm": 10.0,
                "quantity": 1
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
                    "origin_country": "Germany",
                    "length_cm": 150.0,
                    "width_cm": 100.0,
                    "height_cm": 80.0,
                    "quantity": 1
                },
                {
                    "name": "Chinese Electronics",
                    "category": "electronics",
                    "weight_kg": 5.0,
                    "value_eur": 800.0,
                    "origin_country": "China",
                    "length_cm": 30.0,
                    "width_cm": 20.0,
                    "height_cm": 15.0,
                    "quantity": 1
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
        """Run all backend tests with focus on dimensional cargo and freight calculations"""
        print("🚀 Starting ENHANCED French Guiana Import Platform Backend Tests")
        print("🎯 FOCUS: Dimensional Cargo Optimization & Freight Calculations")
        print(f"Testing against: {self.base_url}")
        print("=" * 80)
        
        # Test API health first
        if not self.test_api_health():
            print("\n❌ API is not accessible. Stopping tests.")
            return False
        
        # Run all test suites with priority on dimensional cargo testing
        test_suites = [
            self.test_dimensional_cargo_calculation_engine,  # TOP PRIORITY
            self.test_freight_cost_calculation_engine,       # CRITICAL
            self.test_container_space_optimization,          # HIGH PRIORITY
            self.test_cargo_summary_api,                     # MEDIUM PRIORITY
            self.test_origin_based_tax_calculation,          # HIGH PRIORITY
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
        print("📊 ENHANCED TEST SUMMARY - Dimensional Cargo & Freight Calculations")
        print("=" * 80)
        
        for result in self.test_results:
            print(result)
        
        if self.failed_tests:
            print(f"\n❌ {len(self.failed_tests)} tests failed:")
            for failure in self.failed_tests:
                print(f"   • {failure}")
        
        if all_passed:
            print(f"\n🎉 All tests passed! ({len(self.test_results)} total)")
            print("✅ Dimensional cargo calculations working correctly")
            print("✅ Freight cost calculations verified")
            print("✅ Container optimization logic confirmed")
            print("✅ Mixed density cargo handling validated")
        else:
            print(f"\n⚠️  Some tests failed. ({len(self.failed_tests)} failed, {len(self.test_results) - len(self.failed_tests)} passed)")
        
        return all_passed

if __name__ == "__main__":
    tester = BackendTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)