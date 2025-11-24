import sys
import os
import random
import datetime
import logging
import math
from fastapi import FastAPI, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from faker import Faker

# --- Pydantic < 2 Setup ---
from pydantic import BaseModel as PydanticV1BaseModel
class BaseModel(PydanticV1BaseModel):
    class Config:
        orm_mode = True
        arbitrary_types_allowed = True
# -------------------------

fake = Faker()

# =========================================================
# 1) REALISTIC DATA CATALOGS (Class A - High Velocity)
# =========================================================
# Top 20 "Class A" Products (Real data from your export)
REALISTIC_PRODUCT_CATALOG = [
    {'id': '10-1030201-0118', 'desc': 'Frut Conc Mf Juc Conc 943071/973337 Dhlr', 'unit': 'KG', 'mat_group': '1030201', 'purch_group': '309', 'avg_price': 2.05, 'std_price': 0.01},
    {'id': '13-1300101-0023', 'desc': 'BRAN MEAL', 'unit': 'KG', 'mat_group': '1300101', 'purch_group': '805', 'avg_price': 704.70, 'std_price': 344.14},
    {'id': '10-1030103-0001', 'desc': 'Skim Milk Powder Mh', 'unit': 'KG', 'mat_group': '1030103', 'purch_group': '310', 'avg_price': 1328.03, 'std_price': 1393.89},
    {'id': '10-1030103-0004', 'desc': 'Promilk 85 / Mpc 85', 'unit': 'KG', 'mat_group': '1030103', 'purch_group': '310', 'avg_price': 5992.11, 'std_price': 4195.58},
    {'id': '10-1030201-0004', 'desc': 'Apple Juice Concentrate', 'unit': 'KG', 'mat_group': '1030201', 'purch_group': '309', 'avg_price': 1679.42, 'std_price': 1140.53},
    {'id': '10-1030201-0056', 'desc': 'Conc Mf Mango 28 Bx - Alphonso', 'unit': 'KG', 'mat_group': '1030201', 'purch_group': '309', 'avg_price': 7.07, 'std_price': 0.46},
    {'id': '10-1030103-0010', 'desc': 'Yellow Butter', 'unit': 'KG', 'mat_group': '1030103', 'purch_group': '310', 'avg_price': 7283.33, 'std_price': 677.63},
    {'id': '10-1030201-0035', 'desc': 'Conc Mf Orange 65 Bx', 'unit': 'KG', 'mat_group': '1030201', 'purch_group': '309', 'avg_price': 11.48, 'std_price': 1.44},
    {'id': '10-1030101-0003', 'desc': 'Skimmed Milk Powder (Medium Heat)', 'unit': 'KG', 'mat_group': '1030101', 'purch_group': '310', 'avg_price': 10400.00, 'std_price': 0.0},
    {'id': '10-1030103-0002', 'desc': 'Whole Milk Powder', 'unit': 'KG', 'mat_group': '1030103', 'purch_group': '310', 'avg_price': 1436.84, 'std_price': 1432.46},
    {'id': '10-1030201-0012', 'desc': 'Red Grape Juice Concentrate 65', 'unit': 'KG', 'mat_group': '1030201', 'purch_group': '309', 'avg_price': 7.04, 'std_price': 1.03},
    {'id': '10-1030201-0067', 'desc': 'Conc Mf Mango 28 Bx - Totapuri', 'unit': 'KG', 'mat_group': '1030201', 'purch_group': '309', 'avg_price': 4.18, 'std_price': 0.13},
    {'id': '10-1030103-0021', 'desc': 'Butter Unsalted 82%', 'unit': 'KG', 'mat_group': '1030103', 'purch_group': '310', 'avg_price': 6730.00, 'std_price': 233.35},
    {'id': '13-1300101-0021', 'desc': 'ALFALFA HAY', 'unit': 'TO', 'mat_group': '1300101', 'purch_group': '805', 'avg_price': 425.00, 'std_price': 2.25},
    {'id': '13-1300101-0001', 'desc': 'Yellow Corn', 'unit': 'TO', 'mat_group': '1300101', 'purch_group': '805', 'avg_price': 251.39, 'std_price': 13.56},
    {'id': '10-1030201-0009', 'desc': 'Lemon Juice Concentrate 400 Gpl', 'unit': 'KG', 'mat_group': '1030201', 'purch_group': '309', 'avg_price': 12.53, 'std_price': 1.02},
    {'id': '10-1030103-0003', 'desc': 'Butter Milk Powder', 'unit': 'KG', 'mat_group': '1030103', 'purch_group': '310', 'avg_price': 10307.14, 'std_price': 286.04},
    {'id': '13-1300101-0022', 'desc': 'Rhodes Grass Hay', 'unit': 'TO', 'mat_group': '1300101', 'purch_group': '805', 'avg_price': 1680.00, 'std_price': 0.0},
    {'id': '13-1300101-0003', 'desc': 'Soya Bean Meal', 'unit': 'TO', 'mat_group': '1300101', 'purch_group': '805', 'avg_price': 486.20, 'std_price': 10.43},
    {'id': '10-1030201-0008', 'desc': 'Guava Puree', 'unit': 'KG', 'mat_group': '1030201', 'purch_group': '309', 'avg_price': 3.87, 'std_price': 0.13}
]

# =========================================================
# 2) AUGMENT CATALOG (Class C - Long Tail)
# =========================================================
# Generate 15,000 diverse items to simulate the "Long Tail" of procurement

EXTENDED_CATALOG = []
CATALOG_WEIGHTS = []
CHURNED_ITEMS = set()

# --- A: Add Class A Items (High Weight) ---
for p in REALISTIC_PRODUCT_CATALOG:
    EXTENDED_CATALOG.append(p)
    # Weight 500 means these are picked 1000x more often than tail items
    CATALOG_WEIGHTS.append(500) 

# --- B: Generate Class C Items (Low Weight) ---
LONG_TAIL_SIZE = 15000 
SPARE_PARTS = ['Valve', 'Gasket', 'Bearing', 'Sensor', 'Filter', 'Switch', 'Bolt', 'Nozzle']
SERVICES    = ['Repair', 'Inspection', 'Cleaning', 'Transport', 'Consulting', 'Calibration']
CONSUMABLES = ['Gloves', 'Paper', 'Ink', 'Solvent', 'Tape']

for i in range(LONG_TAIL_SIZE):
    # Determine Type
    rand_val = random.random()
    
    if rand_val < 0.60: 
        # 60% Spare Parts (Physical, Medium Price)
        cat_type = "SPARE"
        desc_base = random.choice(SPARE_PARTS)
        unit = "PC"
        avg_price = round(random.uniform(50, 800), 2)
        mat_group = "5000100"
        id_prefix = "LT-SP"
        
    elif rand_val < 0.90:
        # 30% Services (Intangible, High Price Variance)
        cat_type = "SERVICE"
        desc_base = random.choice(SERVICES)
        unit = "AU" # Activity Unit
        avg_price = round(random.uniform(500, 5000), 2)
        mat_group = "9000000"
        id_prefix = "LT-SVC"
        
    else:
        # 10% Consumables (Physical, Very Low Price)
        cat_type = "CONSUMABLE"
        desc_base = random.choice(CONSUMABLES)
        unit = "BOX"
        avg_price = round(random.uniform(5, 50), 2)
        mat_group = "4000100"
        id_prefix = "LT-CON"

    # 20% Churn Rate (Discontinued items)
    is_churned = random.random() < 0.20
    
    item = {
        'id': f'{id_prefix}-{1000+i}',
        'desc': f'{desc_base} - Type {random.randint(100,999)}',
        'unit': unit,
        'mat_group': mat_group,
        'purch_group': '999',
        'avg_price': avg_price,
        'std_price': 0,
        'is_churned': is_churned 
    }
    
    EXTENDED_CATALOG.append(item)
    
    if is_churned:
        CHURNED_ITEMS.add(item['id'])
        # Churned items are extremely rare AND blocked by date logic
        CATALOG_WEIGHTS.append(0.05) 
    else:
        # Normal tail items are rare
        CATALOG_WEIGHTS.append(0.5)

# =========================================================
# 3) METADATA
# =========================================================
SUPPLIERS = [
    '20000431', '20000614', '20000569', '20000808', '20000683', '20001117', 
    '10000004', '10004294', '10004153', '10004893', '20000433', '10000251',
    '20000063', '10004837', '20001162'
]
PURCHASING_GROUPS = ['310', '309', '805', '210', '806', '302', '803', '301', '500']
DOC_TYPES = ['ZIP1', 'ZLP1', 'ZFVP']
ALL_PLANTS = ['1152', '1153', '1283', '1160', '1201', '5001', '1303', '1301', '1053', '1001']

# =========================================================
# 4) API DATA MODELS
# =========================================================

class PurchaseOrderItem(BaseModel):
    item_number: int
    product_id: str
    description: str
    plant: str
    material_group: str
    quantity: float
    purchasing_group: str
    unit: str
    unit_price: float
    net_value: float
    gross_value: float
    effective_value: float

class PurchaseOrder(BaseModel):
    purchase_order_id: str
    company_code: str
    doc_category: str
    doc_type: str
    status: str
    created_date: datetime.date
    created_by: str
    last_modified: datetime.date
    supplier_id: str
    purchasing_org: str
    purchasing_group: str
    total_value: float
    currency: str
    items: List[PurchaseOrderItem]

class Pagination(BaseModel):
    total: int
    limit: int
    offset: int
    returned: int
    has_more: bool

class APIResponse(BaseModel):
    data: List[PurchaseOrder]
    pagination: Pagination

# =========================================================
# 5) SMART GENERATORS
# =========================================================

def _generate_fake_item(po_id_num: int, item_num: int, header_purch_group: str, po_date: datetime.date) -> PurchaseOrderItem:
    """
    Generates a line item. 
    Enforces Churn logic: Discontinued items cannot appear in recent dates.
    """
    # Retrying selection if churn logic fails (rejection sampling)
    for _ in range(10):
        # Weighted selection from the massive catalog
        product = random.choices(EXTENDED_CATALOG, weights=CATALOG_WEIGHTS, k=1)[0]
        
        is_churned = product.get('is_churned', False)
        days_ago = (datetime.date.today() - po_date).days
        
        # If churned, it stopped being sold 90 days ago
        if is_churned and days_ago < 90:
            continue
        else:
            break
    
    # Plant logic
    plant = random.choice(ALL_PLANTS)

    # Quantity Logic: Class A vs Long Tail
    if product in REALISTIC_PRODUCT_CATALOG:
        # Class A: Bulk orders (Log-normal distribution centered around ~1000)
        qty = round(random.lognormvariate(6.5, 1.2), 2) 
    else:
        # Long Tail: Small orders (1-20 units)
        # Services usually 1 unit, parts maybe more
        if "SVC" in product['id']:
            qty = 1.0
        else:
            qty = round(random.randint(1, 20), 2)

    qty = max(qty, 1)
    qty = min(qty, 50000) # Safety cap
    
    # Price Logic (Mean + Std Dev)
    avg = product['avg_price']
    std = product.get('std_price', 0)
    if std > 0:
        unit_price = abs(random.gauss(avg, std)) 
    else:
        # Small random variance for generated items
        unit_price = avg * random.uniform(0.90, 1.10)
    
    unit_price = round(unit_price, 2)
    net_value = round(qty * unit_price, 2)
    
    item_purch_group = product.get('purch_group') or header_purch_group

    return PurchaseOrderItem(
        item_number=item_num * 10,
        product_id=product['id'],
        description=product['desc'],
        material_group=str(product['mat_group']),
        purchasing_group=item_purch_group,
        unit=product['unit'],
        plant=str(plant),
        quantity=qty,
        unit_price=unit_price,
        net_value=net_value,
        gross_value=net_value,
        effective_value=net_value
    )

def generate_fake_po(po_id_num: int, date_filter_start: Optional[datetime.date] = None) -> PurchaseOrder:
    # Seed for header consistency
    random.seed(f"po-{po_id_num}")
    
    # 1. Generate Date FIRST (Product selection depends on it)
    today = datetime.date.today()
    if date_filter_start:
        # Daily Mode
        safe_start = min(date_filter_start, today)
        created_date = fake.date_between(start_date=safe_start, end_date=today)
    else:
        # Historical Mode: 1 Year Back
        one_year_ago = today - datetime.timedelta(days=365)
        created_date = fake.date_between(start_date=one_year_ago, end_date=today)
    
    last_modified = created_date + datetime.timedelta(days=random.randint(0, 5))

    # 2. Generate Items based on Date
    # Reset seed with date to ensure item variation if date changes
    # Note: random.choices inside _generate_fake_item uses global random state, 
    # so we re-seed here to try and keep it somewhat stable per PO ID.
    random.seed(f"items-{po_id_num}-{created_date}")
    
    supplier = random.choice(SUPPLIERS)
    purch_group = random.choice(PURCHASING_GROUPS)
    doc_type = random.choice(DOC_TYPES)
    creator = fake.user_name() 

    num_items = random.randint(1, 5)
    items = [_generate_fake_item(po_id_num, i, purch_group, created_date) for i in range(1, num_items + 1)]
    
    total_value = round(sum(item.net_value for item in items), 2)
    
    return PurchaseOrder(
        purchase_order_id=f"46000{po_id_num:05d}",
        company_code="1000", 
        doc_category="F",
        doc_type=doc_type,
        status="Released",
        created_date=created_date,
        created_by=str(creator),
        last_modified=last_modified,
        supplier_id=str(supplier),
        purchasing_org="1000",
        purchasing_group=str(purch_group),
        total_value=total_value,
        currency="USD",
        items=items
    )

# =========================================================
# 6) API ENDPOINT
# =========================================================

app = FastAPI(title="Realistic Client-Data Mock PO API (v3 - RFM Optimized)")

HISTORICAL_TOTAL = 200_000
DAILY_TOTAL = 1_000

@app.get("/purchase-orders", response_model=APIResponse)
def get_purchase_orders(
    limit: int = Query(100, ge=1, le=100),
    offset: int = Query(0, ge=0),
    start_date: Optional[str] = Query(None, description="YYYY-MM-DD")
):
    
    filter_date_obj = None
    
    if start_date:
        # DAILY MODE
        total_records = DAILY_TOTAL
        current_offset = offset
        current_limit = min(limit, total_records - current_offset)
        start_id = HISTORICAL_TOTAL + 1 
        try:
            filter_date_obj = datetime.datetime.strptime(start_date, "%Y-%m-%d").date()
        except ValueError:
            pass 
    else:
        # HISTORICAL MODE
        total_records = HISTORICAL_TOTAL
        current_offset = offset
        current_limit = min(limit, total_records - current_offset)
        start_id = 1

    data = []
    if current_limit > 0:
        start_index = current_offset
        end_index = current_offset + current_limit
        
        for i in range(start_index, end_index):
            po_id = i + start_id
            data.append(generate_fake_po(po_id, date_filter_start=filter_date_obj))

    pagination = Pagination(
        total=total_records,
        limit=limit,
        offset=offset,
        returned=len(data),
        has_more=(current_offset + len(data)) < total_records
    )
    
    return APIResponse(data=data, pagination=pagination)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Realistic Client-Data Mock PO API (v3 - RFM Optimized)."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)