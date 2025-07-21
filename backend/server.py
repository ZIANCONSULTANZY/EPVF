from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import uuid
from datetime import datetime
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="French Guiana Import Optimization Platform")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class ProductCategory(str, Enum):
    ELECTRONICS = "electronics"
    FASHION = "fashion" 
    JEWELRY = "jewelry"
    FOOD_SUPPLEMENTS = "food_supplements"
    BOOKS = "books"
    FRUITS_VEGETABLES = "fruits_vegetables"
    VEHICLES = "vehicles"
    MACHINERY = "machinery"
    OTHER = "other"

class RouteType(str, Enum):
    DIRECT_CAYENNE = "direct_cayenne"
    TRANSIT_SURINAME = "transit_suriname"

class ShipmentStatus(str, Enum):
    PLANNING = "planning"
    IN_TRANSIT = "in_transit"
    CUSTOMS = "customs"
    DELIVERED = "delivered"

# Tax rates and fees configuration with origin-based calculations
TAX_CONFIG = {
    "import_duties": {
        # EU Origin products - preferential treatment
        "eu_origin": {
            "electronics": 0.00,  # EU products exempt from import duties
            "fashion": 0.00,
            "jewelry": 0.00,
            "food_supplements": 0.00,
            "books": 0.00,
            "fruits_vegetables": 0.00,
            "vehicles": 0.00,
            "machinery": 0.00,
            "other": 0.00
        },
        # Non-EU Origin products - standard rates
        "non_eu_origin": {
            "electronics": 0.20,
            "fashion": 0.20,
            "jewelry": 0.00,
            "food_supplements": 0.09,
            "books": 0.00,
            "fruits_vegetables": 0.15,
            "vehicles": 0.10,
            "machinery": 0.08,
            "other": 0.12
        }
    },
    "vat": {
        "standard_rate": 0.20,  # 20% VAT on all imports (CIF value)
        "eu_exemption_threshold": 22.0  # EUR - below this threshold, EU goods exempt
    },
    "octroi_de_mer": {
        # EU Origin - reduced/exempted rates due to RUF cooperation
        "eu_origin": {
            "base_rate": 0.05,  # Reduced rate for EU products
            "ruf_regional_reduction": 0.02,  # Additional RUF cooperation benefits
            "transit_suriname_bonus": 0.01  # Extra reduction for regional cooperation
        },
        # Non-EU Origin - standard rates
        "non_eu_origin": {
            "base_rate": 0.15,  # Standard Octroi de Mer rate
            "article_349_reduction": 0.03,  # Article 349 TFEU benefits
            "transit_suriname_bonus": 0.02  # Regional cooperation bonus
        }
    },
    "landing_fees": {
        "cayenne": 850.0,  # EUR per container
        "paramaribo": 425.0  # EUR per container (50% of Cayenne)
    },
    "processing_fees": {
        "cayenne": 150.0,
        "paramaribo": 75.0,
        "transit_fee": 200.0,  # Additional fee for transit through Suriname
        "eu_processing_discount": 0.20  # 20% discount for EU origin products
    },
    "freight_rates": {
        # Sea freight rates per CBM or per ton (whichever is higher)
        "europe_to_cayenne": {"rate_per_cbm": 120.0, "rate_per_ton": 180.0},
        "europe_to_paramaribo": {"rate_per_cbm": 85.0, "rate_per_ton": 140.0},
        "asia_to_cayenne": {"rate_per_cbm": 150.0, "rate_per_ton": 220.0},
        "asia_to_paramaribo": {"rate_per_cbm": 110.0, "rate_per_ton": 180.0},
        "americas_to_cayenne": {"rate_per_cbm": 100.0, "rate_per_ton": 160.0},
        "americas_to_paramaribo": {"rate_per_cbm": 75.0, "rate_per_ton": 130.0},
        # Land transport from Paramaribo to French Guiana
        "paramaribo_to_fg": {"rate_per_cbm": 45.0, "rate_per_ton": 65.0, "base_cost": 200.0}
    },
    "container_specs": {
        "20ft": {"volume_cbm": 33.2, "max_weight_kg": 21600},
        "40ft": {"volume_cbm": 67.7, "max_weight_kg": 26500},
        "40ft_hc": {"volume_cbm": 76.4, "max_weight_kg": 26500}
    },
    "truck_specs": {
        "small_truck": {
            "volume_cbm": 12.0,
            "max_weight_kg": 3500,
            "cost_per_trip": 300,
            "length_m": 4.5,
            "description": "Compact truck for light cargo (electronics, jewelry)"
        },
        "medium_truck": {
            "volume_cbm": 25.0,
            "max_weight_kg": 7500,
            "cost_per_trip": 450,
            "length_m": 7.0,
            "description": "Standard truck for mixed cargo loads"
        },
        "large_truck": {
            "volume_cbm": 45.0,
            "max_weight_kg": 15000,
            "cost_per_trip": 650,
            "length_m": 12.0,
            "description": "Heavy-duty truck for dense cargo (machinery, food)"
        },
        "flatbed_truck": {
            "volume_cbm": 35.0,
            "max_weight_kg": 18000,
            "cost_per_trip": 750,
            "length_m": 13.5,
            "description": "Flatbed for oversized cargo (vehicles, large machinery)"
        }
    },
    "eu_countries": [
        # Major EU countries for origin checking
        "france", "germany", "italy", "spain", "netherlands", "belgium", 
        "portugal", "austria", "denmark", "sweden", "finland", "ireland",
        "greece", "poland", "czech republic", "hungary", "slovakia",
        "slovenia", "estonia", "latvia", "lithuania", "luxembourg",
        "malta", "cyprus", "croatia", "romania", "bulgaria"
    ]
}

# Models
class Product(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    category: ProductCategory
    weight_kg: float
    value_eur: float
    origin_country: str
    hs_code: Optional[str] = None
    # CRITICAL: Adding dimensions for proper landed cost calculations
    length_cm: float
    width_cm: float
    height_cm: float
    quantity: int = 1  # Number of units
    
    # Calculated properties
    @property
    def volume_cbm_per_unit(self) -> float:
        """Calculate volume per unit in cubic meters"""
        return (self.length_cm * self.width_cm * self.height_cm) / 1_000_000
    
    @property
    def total_volume_cbm(self) -> float:
        """Total volume for all units"""
        return self.volume_cbm_per_unit * self.quantity
    
    @property
    def total_weight_kg(self) -> float:
        """Total weight for all units"""
        return self.weight_kg * self.quantity
    
    @property
    def volumetric_weight_kg(self) -> float:
        """Calculate volumetric weight for sea freight (1 CBM = 167 kg)"""
        return self.total_volume_cbm * 167
    
    @property
    def chargeable_weight_kg(self) -> float:
        """Chargeable weight is the maximum of actual or volumetric weight"""
        return max(self.total_weight_kg, self.volumetric_weight_kg)
    
    @property
    def total_value_eur(self) -> float:
        """Total value for all units"""
        return self.value_eur * self.quantity

class CargoSummary(BaseModel):
    total_units: int
    total_weight_kg: float
    total_volume_cbm: float
    total_volumetric_weight_kg: float
    total_chargeable_weight_kg: float
    total_value_eur: float
    container_recommendation: str
    container_utilization_percentage: float
    truck_recommendation: str = "Medium Truck"
    truck_utilization_percentage: float = 0.0
    truck_cost_per_trip: float = 0.0
    estimated_freight_cost_eur: Dict[RouteType, float]

class RouteCalculation(BaseModel):
    route_type: RouteType
    total_cost: float
    import_duty: float
    vat: float = 0.0
    octroi_de_mer: float
    landing_fee: float
    processing_fee: float
    freight_cost: float = 0.0  # Adding freight costs
    land_transport_cost: float = 0.0  # Paramaribo → Saint-Laurent-du-Maroni → FG
    savings_vs_direct: Optional[float] = None
    article_349_savings: float = 0.0  # Combined RUF/Article 349 savings

class Shipment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    products: List[Product]
    origin_port: str
    destination: str = "French Guiana"
    selected_route: RouteType
    status: ShipmentStatus = ShipmentStatus.PLANNING
    created_date: datetime = Field(default_factory=datetime.utcnow)
    estimated_delivery: Optional[datetime] = None
    route_calculations: Dict[RouteType, RouteCalculation] = {}
    notes: Optional[str] = None

class ShipmentCreate(BaseModel):
    products: List[Product]
    origin_port: str
    notes: Optional[str] = None

# Models for configuration management
class TaxConfigUpdate(BaseModel):
    import_duties: Dict[str, Dict[str, float]]
    vat: Dict[str, float]
    octroi_de_mer: Dict[str, Dict[str, float]]
    landing_fees: Dict[str, float]
    processing_fees: Dict[str, float]
    freight_rates: Dict[str, Dict[str, float]]
    container_specs: Dict[str, Dict[str, float]]

class ConfigurationSettings(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "Current Configuration"
    tax_config: Dict
    created_date: datetime = Field(default_factory=datetime.utcnow)
    updated_date: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

class CostComparison(BaseModel):
    direct_route: RouteCalculation
    transit_route: RouteCalculation
    total_savings: float
    savings_percentage: float
    recommendation: str
    cargo_summary: CargoSummary

# Cargo and freight calculation functions
def get_freight_region(origin_country: str) -> str:
    """Determine freight region based on origin country"""
    if is_eu_origin(origin_country):
        return "europe"
    elif origin_country.lower() in ["south korea", "china", "japan", "singapore", "thailand", "vietnam", "malaysia"]:
        return "asia"
    else:
        return "americas"

def recommend_truck(total_volume_cbm: float, total_weight_kg: float) -> tuple[str, dict]:
    """Recommend optimal truck based on cargo volume and weight"""
    truck_specs = TAX_CONFIG["truck_specs"]
    
    # Find trucks that can handle the cargo
    suitable_trucks = []
    for truck_type, specs in truck_specs.items():
        if (total_volume_cbm <= specs["volume_cbm"] and 
            total_weight_kg <= specs["max_weight_kg"]):
            efficiency_score = (total_volume_cbm / specs["volume_cbm"] + 
                              total_weight_kg / specs["max_weight_kg"]) / 2
            cost_per_cbm = specs["cost_per_trip"] / specs["volume_cbm"]
            suitable_trucks.append({
                "type": truck_type,
                "specs": specs,
                "efficiency": efficiency_score,
                "cost_per_cbm": cost_per_cbm
            })
    
    if not suitable_trucks:
        # Need multiple trucks or special handling
        return "multiple_trucks_required", {
            "cost_per_trip": 0,
            "volume_cbm": 0,
            "max_weight_kg": 0,
            "message": "Cargo exceeds single truck capacity"
        }
    
    # Select most efficient truck (best space utilization with reasonable cost)
    best_truck = min(suitable_trucks, key=lambda x: x["cost_per_cbm"] / x["efficiency"])
    return best_truck["type"], best_truck["specs"]

def calculate_cargo_summary(products: List[Product]) -> CargoSummary:
    """Calculate comprehensive cargo summary with container and truck optimization"""
    total_units = sum(p.quantity for p in products)
    total_weight_kg = sum(p.total_weight_kg for p in products)
    total_volume_cbm = sum(p.total_volume_cbm for p in products)
    total_volumetric_weight_kg = sum(p.volumetric_weight_kg for p in products)
    total_chargeable_weight_kg = sum(p.chargeable_weight_kg for p in products)
    total_value_eur = sum(p.total_value_eur for p in products)
    
    # Container recommendation logic (for ocean freight)
    container_specs = TAX_CONFIG["container_specs"]
    container_recommendation = "LCL (Less than Container Load)"
    container_utilization = 0.0
    
    if total_volume_cbm <= container_specs["20ft"]["volume_cbm"] and total_weight_kg <= container_specs["20ft"]["max_weight_kg"]:
        if total_volume_cbm > 15:  # Economic threshold for FCL
            container_recommendation = "20ft Container"
            container_utilization = (total_volume_cbm / container_specs["20ft"]["volume_cbm"]) * 100
    elif total_volume_cbm <= container_specs["40ft"]["volume_cbm"] and total_weight_kg <= container_specs["40ft"]["max_weight_kg"]:
        container_recommendation = "40ft Container"
        container_utilization = (total_volume_cbm / container_specs["40ft"]["volume_cbm"]) * 100
    elif total_volume_cbm <= container_specs["40ft_hc"]["volume_cbm"] and total_weight_kg <= container_specs["40ft_hc"]["max_weight_kg"]:
        container_recommendation = "40ft High Cube Container"
        container_utilization = (total_volume_cbm / container_specs["40ft_hc"]["volume_cbm"]) * 100
    else:
        container_recommendation = "Multiple Containers Required"
        container_utilization = 100.0
    
    # Truck recommendation logic (for land transport)
    truck_type, truck_specs = recommend_truck(total_volume_cbm, total_weight_kg)
    truck_utilization = 0.0
    if truck_specs["volume_cbm"] > 0:
        truck_utilization = (total_volume_cbm / truck_specs["volume_cbm"]) * 100
    
    # Estimate freight costs for different routes
    freight_estimates = {}
    for route in RouteType:
        freight_estimates[route] = estimate_freight_cost(products, route)
    
    return CargoSummary(
        total_units=total_units,
        total_weight_kg=total_weight_kg,
        total_volume_cbm=total_volume_cbm,
        total_volumetric_weight_kg=total_volumetric_weight_kg,
        total_chargeable_weight_kg=total_chargeable_weight_kg,
        total_value_eur=total_value_eur,
        container_recommendation=container_recommendation,
        container_utilization_percentage=container_utilization,
        estimated_freight_cost_eur=freight_estimates,
        truck_recommendation=f"{truck_type.replace('_', ' ').title()}",
        truck_utilization_percentage=truck_utilization,
        truck_cost_per_trip=truck_specs.get("cost_per_trip", 0)
    )

def estimate_freight_cost(products: List[Product], route_type: RouteType) -> float:
    """Estimate freight costs based on cargo dimensions and route"""
    if not products:
        return 0.0
    
    total_volume_cbm = sum(p.total_volume_cbm for p in products)
    total_weight_tons = sum(p.total_weight_kg for p in products) / 1000
    
    # Determine origin region (use first product's origin as representative)
    origin_region = get_freight_region(products[0].origin_country)
    
    # Select freight rates based on route
    if route_type == RouteType.DIRECT_CAYENNE:
        rate_key = f"{origin_region}_to_cayenne"
        rates = TAX_CONFIG["freight_rates"][rate_key]
        
        # Calculate based on volume or weight (whichever is higher)
        volume_cost = total_volume_cbm * rates["rate_per_cbm"]
        weight_cost = total_weight_tons * rates["rate_per_ton"]
        return max(volume_cost, weight_cost)
    
    else:  # Transit through Suriname
        # Ocean leg: Origin to Paramaribo
        ocean_rate_key = f"{origin_region}_to_paramaribo"
        ocean_rates = TAX_CONFIG["freight_rates"][ocean_rate_key]
        
        ocean_volume_cost = total_volume_cbm * ocean_rates["rate_per_cbm"]
        ocean_weight_cost = total_weight_tons * ocean_rates["rate_per_ton"]
        ocean_cost = max(ocean_volume_cost, ocean_weight_cost)
        
        # Land leg: Paramaribo to French Guiana
        land_rates = TAX_CONFIG["freight_rates"]["paramaribo_to_fg"]
        land_volume_cost = total_volume_cbm * land_rates["rate_per_cbm"]
        land_weight_cost = total_weight_tons * land_rates["rate_per_ton"]
        land_cost = max(land_volume_cost, land_weight_cost) + land_rates["base_cost"]
        
        return ocean_cost + land_cost
# Tax calculation functions with origin-based logic  
def is_eu_origin(origin_country: str) -> bool:
    """Check if product originates from EU member state"""
    return origin_country.lower().strip() in TAX_CONFIG["eu_countries"]

def calculate_import_duty(product: Product) -> float:
    """Calculate import duty based on product category and origin (EU vs non-EU)"""
    if is_eu_origin(product.origin_country):
        # EU products are exempt from import duties in French Guiana
        duty_rate = TAX_CONFIG["import_duties"]["eu_origin"].get(product.category.value, 0.00)
    else:
        # Non-EU products subject to standard import duties
        duty_rate = TAX_CONFIG["import_duties"]["non_eu_origin"].get(product.category.value, 0.12)
    
    return product.total_value_eur * duty_rate

def calculate_vat(product: Product) -> float:
    """Calculate VAT (20% on CIF value) with EU exemption threshold"""
    if is_eu_origin(product.origin_country) and product.value_eur < TAX_CONFIG["vat"]["eu_exemption_threshold"]:
        return 0.0  # EU products under €22 are VAT exempt
    
    return product.total_value_eur * TAX_CONFIG["vat"]["standard_rate"]

def calculate_octroi_de_mer(product: Product, route_type: RouteType) -> tuple[float, float]:
    """
    Calculate Octroi de Mer with origin-based rates and RUF/regional cooperation benefits
    Returns: (octroi_amount, ruf_savings)
    """
    if is_eu_origin(product.origin_country):
        # EU products get preferential Octroi de Mer rates
        base_rate = TAX_CONFIG["octroi_de_mer"]["eu_origin"]["base_rate"]
        ruf_reduction = TAX_CONFIG["octroi_de_mer"]["eu_origin"]["ruf_regional_reduction"]
        
        # Additional benefits for Suriname transit (regional cooperation)
        if route_type == RouteType.TRANSIT_SURINAME:
            transit_bonus = TAX_CONFIG["octroi_de_mer"]["eu_origin"]["transit_suriname_bonus"]
            total_reduction = ruf_reduction + transit_bonus
        else:
            total_reduction = ruf_reduction
        
        effective_rate = max(0, base_rate - total_reduction)
        ruf_savings = product.total_value_eur * total_reduction
        
    else:
        # Non-EU products subject to standard Octroi de Mer
        base_rate = TAX_CONFIG["octroi_de_mer"]["non_eu_origin"]["base_rate"]
        article_349_reduction = TAX_CONFIG["octroi_de_mer"]["non_eu_origin"]["article_349_reduction"]
        
        # Additional benefits for Suriname transit
        if route_type == RouteType.TRANSIT_SURINAME:
            transit_bonus = TAX_CONFIG["octroi_de_mer"]["non_eu_origin"]["transit_suriname_bonus"]
            total_reduction = article_349_reduction + transit_bonus
        else:
            total_reduction = article_349_reduction
        
        effective_rate = max(0, base_rate - total_reduction)
        ruf_savings = product.total_value_eur * total_reduction
    
    octroi_amount = product.total_value_eur * effective_rate
    return octroi_amount, ruf_savings

def calculate_route_costs(products: List[Product], route_type: RouteType) -> RouteCalculation:
    """Calculate total costs for a specific route with origin-based calculations and freight"""
    total_value = sum(p.total_value_eur for p in products)
    
    # Calculate all tax components
    total_import_duty = sum(calculate_import_duty(p) for p in products)
    total_vat = sum(calculate_vat(p) for p in products)
    
    # Calculate Octroi de Mer with RUF/regional benefits
    total_octroi = 0.0
    total_ruf_savings = 0.0
    
    for product in products:
        octroi_amount, ruf_savings = calculate_octroi_de_mer(product, route_type)
        total_octroi += octroi_amount
        total_ruf_savings += ruf_savings
    
    # Landing and processing fees with origin-based discounts
    eu_products_value = sum(p.total_value_eur for p in products if is_eu_origin(p.origin_country))
    eu_discount_factor = 1 - (TAX_CONFIG["processing_fees"]["eu_processing_discount"] if eu_products_value > 0 else 0)
    
    # Calculate freight costs based on cargo dimensions
    freight_cost = estimate_freight_cost(products, route_type)
    
    # Land transport cost (only for Suriname transit)
    land_transport_cost = 0.0
    if route_type == RouteType.TRANSIT_SURINAME:
        # Extract land transport from total freight cost
        total_volume_cbm = sum(p.total_volume_cbm for p in products)
        total_weight_tons = sum(p.total_weight_kg for p in products) / 1000
        land_rates = TAX_CONFIG["freight_rates"]["paramaribo_to_fg"]
        land_volume_cost = total_volume_cbm * land_rates["rate_per_cbm"]
        land_weight_cost = total_weight_tons * land_rates["rate_per_ton"]
        land_transport_cost = max(land_volume_cost, land_weight_cost) + land_rates["base_cost"]
    
    if route_type == RouteType.DIRECT_CAYENNE:
        landing_fee = TAX_CONFIG["landing_fees"]["cayenne"]
        processing_fee = TAX_CONFIG["processing_fees"]["cayenne"] * eu_discount_factor
    else:  # Transit through Suriname
        landing_fee = TAX_CONFIG["landing_fees"]["paramaribo"]
        processing_fee = (TAX_CONFIG["processing_fees"]["paramaribo"] + TAX_CONFIG["processing_fees"]["transit_fee"]) * eu_discount_factor
    
    # Calculate total costs including freight
    total_cost = total_import_duty + total_vat + total_octroi + landing_fee + processing_fee + freight_cost
    
    return RouteCalculation(
        route_type=route_type,
        total_cost=max(0, total_cost),
        import_duty=total_import_duty,
        vat=total_vat,
        octroi_de_mer=total_octroi,
        landing_fee=landing_fee,
        processing_fee=processing_fee,
        freight_cost=freight_cost,
        land_transport_cost=land_transport_cost,
        article_349_savings=total_ruf_savings
    )

# API Routes
@api_router.get("/")
async def root():
    return {"message": "French Guiana Import Optimization Platform API"}

@api_router.post("/calculate-costs", response_model=CostComparison)
async def calculate_costs(products: List[Product]):
    """Calculate and compare costs for both routes with cargo summary"""
    try:
        # Calculate cargo summary first
        cargo_summary = calculate_cargo_summary(products)
        
        direct_calc = calculate_route_costs(products, RouteType.DIRECT_CAYENNE)
        transit_calc = calculate_route_costs(products, RouteType.TRANSIT_SURINAME)
        
        # Add savings comparison
        transit_calc.savings_vs_direct = direct_calc.total_cost - transit_calc.total_cost
        
        total_savings = direct_calc.total_cost - transit_calc.total_cost
        savings_percentage = (total_savings / direct_calc.total_cost * 100) if direct_calc.total_cost > 0 else 0
        
        recommendation = "Transit through Suriname" if total_savings > 0 else "Direct to Cayenne"
        
        return CostComparison(
            direct_route=direct_calc,
            transit_route=transit_calc,
            total_savings=total_savings,
            savings_percentage=savings_percentage,
            recommendation=recommendation,
            cargo_summary=cargo_summary
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error calculating costs: {str(e)}")

@api_router.post("/cargo-summary", response_model=CargoSummary)
async def get_cargo_summary(products: List[Product]):
    """Calculate cargo summary with container optimization"""
    try:
        return calculate_cargo_summary(products)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error calculating cargo summary: {str(e)}")

@api_router.post("/shipments", response_model=Shipment)
async def create_shipment(shipment_data: ShipmentCreate):
    """Create a new shipment with route calculations"""
    try:
        # Calculate costs for both routes
        direct_calc = calculate_route_costs(shipment_data.products, RouteType.DIRECT_CAYENNE)
        transit_calc = calculate_route_costs(shipment_data.products, RouteType.TRANSIT_SURINAME)
        transit_calc.savings_vs_direct = direct_calc.total_cost - transit_calc.total_cost
        
        # Determine optimal route
        selected_route = RouteType.TRANSIT_SURINAME if transit_calc.savings_vs_direct > 0 else RouteType.DIRECT_CAYENNE
        
        shipment = Shipment(
            products=shipment_data.products,
            origin_port=shipment_data.origin_port,
            selected_route=selected_route,
            route_calculations={
                RouteType.DIRECT_CAYENNE: direct_calc,
                RouteType.TRANSIT_SURINAME: transit_calc
            },
            notes=shipment_data.notes
        )
        
        # Save to database
        await db.shipments.insert_one(shipment.dict())
        return shipment
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error creating shipment: {str(e)}")

@api_router.get("/shipments", response_model=List[Shipment])
async def get_shipments():
    """Get all shipments"""
    try:
        shipments = await db.shipments.find().sort("created_date", -1).to_list(100)
        return [Shipment(**shipment) for shipment in shipments]
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error retrieving shipments: {str(e)}")

@api_router.get("/shipments/{shipment_id}", response_model=Shipment)
async def get_shipment(shipment_id: str):
    """Get specific shipment by ID"""
    try:
        shipment = await db.shipments.find_one({"id": shipment_id})
        if not shipment:
            raise HTTPException(status_code=404, detail="Shipment not found")
        return Shipment(**shipment)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error retrieving shipment: {str(e)}")

@api_router.get("/tax-config")
async def get_tax_config():
    """Get current tax configuration and rates with origin-based rules"""
    return {
        "tax_rates": TAX_CONFIG,
        "ruf_benefits": {
            "description": "French Guiana as RUF region enjoys special trade advantages",
            "eu_product_benefits": {
                "import_duties": "EU products exempt from import duties",
                "octroi_reduction": "5% base rate vs 15% for non-EU products",
                "processing_discount": "20% discount on processing fees",
                "vat_exemption": "Products under €22 exempt from VAT"
            },
            "regional_cooperation": {
                "suriname_transit": "Additional 1-2% Octroi reduction for regional cooperation",
                "landing_fee_savings": "50% savings using Paramaribo vs Cayenne"
            },
            "article_349_tfeu": "DOM regions benefit from special EU considerations for neighboring trade"
        },
        "origin_classification": {
            "eu_countries": list(TAX_CONFIG["eu_countries"]),
            "benefits": "Products from EU member states receive preferential tax treatment"
        }
    }

@api_router.get("/configuration", response_model=ConfigurationSettings)
async def get_current_configuration():
    """Get the current active configuration"""
    try:
        # Check if there's an active configuration in the database
        config = await db.configurations.find_one({"is_active": True})
        if config:
            return ConfigurationSettings(**config)
        else:
            # Create default configuration from TAX_CONFIG
            default_config = ConfigurationSettings(
                name="Default Configuration",
                tax_config=TAX_CONFIG
            )
            await db.configurations.insert_one(default_config.dict())
            return default_config
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error retrieving configuration: {str(e)}")

@api_router.post("/configuration", response_model=ConfigurationSettings)
async def update_configuration(config_update: TaxConfigUpdate):
    """Update the current configuration"""
    try:
        # Deactivate current configuration
        await db.configurations.update_many({}, {"$set": {"is_active": False}})
        
        # Create new active configuration
        new_config = ConfigurationSettings(
            name="Updated Configuration",
            tax_config=config_update.dict(),
            updated_date=datetime.utcnow()
        )
        
        # Save to database
        await db.configurations.insert_one(new_config.dict())
        
        # Update the global TAX_CONFIG
        global TAX_CONFIG
        TAX_CONFIG.update(config_update.dict())
        
        return new_config
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error updating configuration: {str(e)}")

@api_router.get("/configuration/history")
async def get_configuration_history():
    """Get configuration history"""
    try:
        configs = await db.configurations.find().sort("created_date", -1).to_list(50)
        return [ConfigurationSettings(**config) for config in configs]
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error retrieving configuration history: {str(e)}")

@api_router.post("/configuration/reset")
async def reset_to_default_configuration():
    """Reset configuration to default values"""
    try:
        # Deactivate all configurations
        await db.configurations.update_many({}, {"$set": {"is_active": False}})
        
        # Create fresh default configuration
        default_config = ConfigurationSettings(
            name="Reset to Default",
            tax_config=TAX_CONFIG
        )
        
        await db.configurations.insert_one(default_config.dict())
        return {"message": "Configuration reset to default successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error resetting configuration: {str(e)}")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()