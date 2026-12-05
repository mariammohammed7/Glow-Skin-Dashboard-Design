"""Create linked, seeded CSV data and a relational SQLite database."""
import calendar
import csv
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path
# A fixed seed makes the generated coursework data reproducible.
random.seed(42)
BASE = Path(__file__).parent
DATA = BASE / 'data'
DB = BASE / 'database' / 'glow_skin.db'
DATA.mkdir(exist_ok=True)
DB.parent.mkdir(exist_ok=True)

def csvout(name, rows):
    with (DATA / name).open('w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
branch_locations = [
    ('Glow Skin Cairo', 'Egypt', 'Cairo', '12 Tahrir Square', '2018-04-12'),
    ('Glow Skin Dubai', 'UAE', 'Dubai', 'Dubai Mall, Financial Centre Rd', '2019-08-20'),
    ('Glow Skin Riyadh', 'Saudi Arabia', 'Riyadh', 'Olaya Street 88', '2020-02-14'),
    ('Glow Skin London', 'United Kingdom', 'London', '42 Regent Street', '2020-11-03'),
    ('Glow Skin Paris', 'France', 'Paris', '18 Rue de Rivoli', '2021-06-18'),
    ('Glow Skin Toronto', 'Canada', 'Toronto', '220 Yonge Street', '2022-03-25'),
    ('Glow Skin Singapore', 'Singapore', 'Singapore', 'ION Orchard, Orchard Turn', '2022-09-10'),
]
# Create the seven retail locations used by the sales records.
branches = []
for branch_number, location in enumerate(branch_locations, 1):
    name, country, city, address, opening_date = location
    branches.append({
        'Branch ID': f'BR{branch_number:02}',
        'Branch Name': name,
        'Country': country,
        'City': city,
        'Address': address,
        'Manager ID': f'E{branch_number:03}',
        'Opening Date': opening_date,
        'Number of Employees': 11 + branch_number % 4,
    })

first = [
    'Amira Hassan', 'Omar Nasser', 'Lina Farouk', 'Youssef Adel', 'Maya Saleh',
    'Karim Mansour', 'Nour Ibrahim', 'Adam Khalil', 'Sara Mostafa', 'Ziad Mahmoud',
    'Jana Samir', 'Tarek Amin', 'Leila Saad', 'Rami Younis', 'Farah Kamel',
    'Hadi Fawzi', 'Mariam Ashraf', 'Samir Habib', 'Dina Waleed', 'Kareem Riad',
]
surnames = [
    'Hassan', 'Nasser', 'Farouk', 'Adel', 'Saleh', 'Mansour', 'Ibrahim', 'Khalil',
    'Mostafa', 'Mahmoud', 'Samir', 'Amin', 'Saad', 'Younis', 'Kamel', 'Fawzi',
    'Ashraf', 'Habib', 'Waleed', 'Riad', 'Sayed', 'Hegazy', 'Lotfy', 'Bakr',
    'Fathy', 'Zaki', 'Gaber', 'Rashad', 'Mokhtar', 'Ezzat', 'Tawfik', 'Yacoub',
    'Shaker', 'Ragab', 'Aziz',
]
jobs = [
    'Branch Manager', 'Sales Consultant', 'Sales Consultant', 'Sales Consultant',
    'Inventory Manager', 'Accountant', 'Sales Consultant', 'Marketing Associate',
]
# Build a staff roster and assign employees to their home branch.
employees = []
for i in range(1, 92):
    b = (i - 1) % 7 + 1
    job = jobs[(i - 1) % len(jobs)]
    salary_by_job = {
        'Branch Manager': 6800,
        'Sales Consultant': 2900,
        'Inventory Manager': 3900,
        'Accountant': 4100,
        'Marketing Associate': 3600,
    }
    branch_salary_factors = [1, 1.12, 0.92, 1.25, 0.78, 1.05, 0.95]
    employees.append({
        'Employee ID': f'E{i:03}',
        'Full Name': f'{first[(i - 1) % len(first)].split()[0]} {surnames[(i - 1) // len(first)]}',
        'Job Title': job,
        'Department': (
            'Sales' if 'Sales' in job
            else 'Operations' if 'Inventory' in job
            else 'Finance' if job == 'Accountant'
            else 'Management'
        ),
        'Branch ID': f'BR{b:02}',
        'Manager ID': 'E001' if i > 1 else '',
        'Salary': round(
            salary_by_job[job] * branch_salary_factors[b - 1],
            2,
        ),
        'Hire Date': str(date(2018, 1, 1) + timedelta(days=i * 71 % 3100)),
        'Employment Status': 'Active',
    })

categories = [
    'Facial Cleansers', 'Moisturizers', 'Sunscreens', 'Serums', 'Toners',
    'Face Masks', 'Exfoliators', 'Eye Creams', 'Lip Care', 'Acne Care',
]
brands = ['Dew Theory', 'Nile Botanics', 'Pure Form', 'Sol & Skin', 'Lumiere Lab']
adjectives = ['Daily', 'Calm', 'Radiance', 'Barrier', 'Hydra', 'Clear', 'Renew', 'Silk', 'Mineral', 'Night']
types = [
    'Gel Cleanser', 'Cream', 'SPF 50 Fluid', 'Vitamin C Serum',
    'Balancing Toner', 'Hydrogel Mask', 'AHA Polish', 'Eye Balm',
    'Lip Treatment', 'Spot Corrector',
]
supplier_sources = [
    ('Nile Naturals', 'Egypt'),
    ('Alpine Ingredients', 'Switzerland'),
    ('Seoul Beauty Supply', 'South Korea'),
    ('Coastal Care', 'United Kingdom'),
    ('Desert Bloom Trading', 'UAE'),
    ('Maple Leaf Wellness', 'Canada'),
]
suppliers = []
for supplier_number, (name, country) in enumerate(supplier_sources, 1):
    suppliers.append({
        'Supplier ID': f'S{supplier_number:02}',
        'Supplier Name': name,
        'Country': country,
        'Contact Information': f"orders@{name.lower().replace(' ', '')}.example",
        'Supplier Category': 'Skincare',
    })
# Create a catalog with ten categories and distinct product names.
products = []
for i in range(100):
    cat = categories[i % 10]
    price = round([16, 25, 28, 34, 19, 12, 22, 29, 10, 18][i % 10] * [0.8, 1.15, 1, 1.25, 1.1][i % 5], 2)
    cost = round(price * [0.36, 0.4, 0.42, 0.33, 0.38][i % 5], 2)
    products.append({
        'Product ID': f'P{i + 1:03}',
        'Product Name': f'{adjectives[i // 10]} {types[i % 10]}',
        'Brand': brands[i % len(brands)],
        'Category': cat,
        'Selling Price': price,
        'Purchase Cost': cost,
        'Supplier ID': f'S{i % 6 + 1:02}',
        'Description': f'{adjectives[i // 10]} skincare formula for everyday use.',
        'Availability Status': 'Active',
    })
# Generate customer records across the branch markets.
customers = []
places = [
    ('Egypt', 'Cairo'),
    ('UAE', 'Dubai'),
    ('Saudi Arabia', 'Riyadh'),
    ('United Kingdom', 'London'),
    ('France', 'Paris'),
    ('Canada', 'Toronto'),
    ('Singapore', 'Singapore'),
]
for i in range(1, 701):
    co, city = places[i * 3 % 7]
    customers.append({
        'Customer ID': f'C{i:04}',
        'Customer Name': (
            f'{first[(i - 1) % 20].split()[0]} {surnames[(i - 1) // 20]}'
        ),
        'Country': co,
        'City': city,
        'Registration Date': str(
            date(2022, 1, 1) + timedelta(days=i * 17 % 1800)
        ),
        'Customer Type': ['New', 'Returning', 'Loyal'][i % 3],
    })
# Generate dated sales with seasonal demand and internally consistent totals.
sales = []
factors = [0.82, 1.16, 0.94, 1.25, 1.08, 1.2, 0.88]
catweights = [1.2, 1.05, 0.92, 1.18, 0.85, 0.75, 0.82, 0.72, 0.78, 1.15]
for year in range(2023, 2027):
    for month in range(1, 13):
        season = [1.02, 0.96, 1.05, 1, 1.08, 1.1, 1.02, 0.98, 1.05, 1.12, 1.28, 1.36][month - 1]
        growth = 1 + (year - 2023) * 0.105
        for j in range(110):
            bi = (j * 5 + month + year) % 7
            pi = random.choices(range(100), weights=[catweights[x % 10] for x in range(100)])[0]
            p = products[pi]
            day = 1 + (j * 3 + month) % calendar.monthrange(year, month)[1]
            q = max(1, round(random.triangular(1, 9, 3) * factors[bi] * season))
            price = float(p['Selling Price'])
            discount = round(price * q * [0.02, 0.04, 0.06, 0.03][(j + month) % 4], 2)
            revenue = round(price * q - discount, 2)
            cost = round(float(p['Purchase Cost']) * q, 2)
            dt = date(year, month, day)
            sid = len(sales) + 1
            emp = bi + 1 + (j * 7 + month) % 13 * 7
            sales.append({
                'Sale ID': f'SL{sid:06}',
                'Transaction ID': f'T{sid:06}',
                'Product ID': p['Product ID'],
                'Branch ID': f'BR{bi + 1:02}',
                'Employee ID': f'E{emp:03}',
                'Customer ID': f'C{sid * 13 % 700 + 1:04}',
                'Sale Date': dt.isoformat(),
                'Quantity Sold': q,
                'Unit Price': price,
                'Discount': discount,
                'Total Revenue': revenue,
                'Total Cost': cost,
                'Profit': round(revenue - cost, 2),
            })
# Record monthly operating costs for each branch.
expenses = []
for b in range(7):
    for year in range(2023, 2027):
        for month in range(1, 13):
            expense_categories = [
                ('Rent', 8500),
                ('Salaries', 18200),
                ('Utilities', 1650),
                ('Marketing', 2300),
                ('Transportation', 1100),
                ('Maintenance', 900),
                ('Other Operating Expenses', 750),
            ]
            for cat, base in expense_categories:
                amt = round(base * factors[b] * random.uniform(0.93, 1.08) * (1 + (year - 2023) * 0.04), 2)
                expenses.append({
                    'Expense ID': f'EX{len(expenses) + 1:05}',
                    'Branch ID': f'BR{b + 1:02}',
                    'Expense Category': cat,
                    'Expense Date': date(year, month, 25).isoformat(),
                    'Amount': amt,
                    'Description': f"{cat} - {branches[b]['Branch Name']}",
                })
# Capture a point-in-time inventory snapshot for every branch-product pair.
inventory = []
for b in range(7):
    for i, p in enumerate(products):
        stock = random.randint(14, 155)
        minimum = 24 + i % 4 * 5
        inventory.append({
            'Inventory ID': f'IN{len(inventory) + 1:05}',
            'Product ID': p['Product ID'],
            'Branch ID': f'BR{b + 1:02}',
            'Available Stock': stock,
            'Minimum Stock Level': minimum,
            'Last Restock Date': '2026-10-15',
            'Inventory Status': 'Reorder' if stock < minimum else 'In Stock',
        })
# Generate supplier purchases that reference the product catalog.
purchases = []
for i in range(300):
    p = products[i % 100]
    d = date(2023, 1, 1) + timedelta(days=i * 5)
    q = 100 + i * 37 % 400
    cost = float(p['Purchase Cost'])
    purchases.append({
        'Purchase ID': f'PU{i + 1:04}',
        'Supplier ID': p['Supplier ID'],
        'Product ID': p['Product ID'],
        'Purchase Date': d.isoformat(),
        'Quantity Purchased': q,
        'Unit Cost': cost,
        'Total Purchase Cost': round(q * cost, 2),
    })
# Add branch marketing campaigns for the historical reporting period.
marketing = []
for i in range(84):
    b = i % 7
    y = 2023 + i // 21
    m = i % 12 + 1
    budget = round(800 + random.random() * 4200, 2)
    rev = round(budget * (2.5 + random.random() * 4), 2)
    marketing.append({
        'Campaign ID': f'MK{i + 1:04}',
        'Campaign Name': [
            'Glow Days', 'Hydration Edit', 'Sun Care Season',
            'Skin Reset', 'Holiday Radiance',
        ][i % 5],
        'Campaign Type': ['Digital', 'In-Store', 'Influencer'][i % 3],
        'Branch ID': f'BR{b + 1:02}',
        'Start Date': date(y, m, 1).isoformat(),
        'End Date': date(y, m, min(28, calendar.monthrange(y, m)[1])).isoformat(),
        'Marketing Budget': budget,
        'Campaign Revenue': rev,
    })

# Keep each CSV source separate before importing it into SQLite.
tables = {
    'Branches.csv': branches,
    'Employees.csv': employees,
    'Products.csv': products,
    'Sales.csv': sales,
    'Customers.csv': customers,
    'Inventory.csv': inventory,
    'Expenses.csv': expenses,
    'Suppliers.csv': suppliers,
    'Marketing.csv': marketing,
    'Purchases.csv': purchases,
}
for name, rows in tables.items():
    csvout(name, rows)
# Define the relational tables and their key relationships.
spec = {
    'branches': (
        'branch_id TEXT PRIMARY KEY, branch_name TEXT, country TEXT, city TEXT, '
        'address TEXT, manager_id TEXT, opening_date TEXT, number_of_employees INTEGER',
        'Branches.csv',
    ),
    'employees': (
        'employee_id TEXT PRIMARY KEY, full_name TEXT, job_title TEXT, department TEXT, '
        'branch_id TEXT REFERENCES branches(branch_id), manager_id TEXT, salary REAL, '
        'hire_date TEXT, employment_status TEXT',
        'Employees.csv',
    ),
    'suppliers': (
        'supplier_id TEXT PRIMARY KEY, supplier_name TEXT, country TEXT, '
        'contact_information TEXT, supplier_category TEXT',
        'Suppliers.csv',
    ),
    'products': (
        'product_id TEXT PRIMARY KEY, product_name TEXT, brand TEXT, category TEXT, '
        'selling_price REAL, purchase_cost REAL, '
        'supplier_id TEXT REFERENCES suppliers(supplier_id), description TEXT, '
        'availability_status TEXT',
        'Products.csv',
    ),
    'customers': (
        'customer_id TEXT PRIMARY KEY, customer_name TEXT, country TEXT, city TEXT, '
        'registration_date TEXT, customer_type TEXT',
        'Customers.csv',
    ),
    'sales': (
        'sale_id TEXT PRIMARY KEY, transaction_id TEXT, '
        'product_id TEXT REFERENCES products(product_id), '
        'branch_id TEXT REFERENCES branches(branch_id), '
        'employee_id TEXT REFERENCES employees(employee_id), '
        'customer_id TEXT REFERENCES customers(customer_id), sale_date TEXT, '
        'quantity_sold INTEGER, unit_price REAL, discount REAL, total_revenue REAL, '
        'total_cost REAL, profit REAL',
        'Sales.csv',
    ),
    'inventory': (
        'inventory_id TEXT PRIMARY KEY, product_id TEXT REFERENCES products(product_id), '
        'branch_id TEXT REFERENCES branches(branch_id), available_stock INTEGER, '
        'minimum_stock_level INTEGER, last_restock_date TEXT, inventory_status TEXT',
        'Inventory.csv',
    ),
    'expenses': (
        'expense_id TEXT PRIMARY KEY, branch_id TEXT REFERENCES branches(branch_id), '
        'expense_category TEXT, expense_date TEXT, amount REAL, description TEXT',
        'Expenses.csv',
    ),
    'marketing': (
        'campaign_id TEXT PRIMARY KEY, campaign_name TEXT, campaign_type TEXT, '
        'branch_id TEXT REFERENCES branches(branch_id), start_date TEXT, end_date TEXT, '
        'marketing_budget REAL, campaign_revenue REAL',
        'Marketing.csv',
    ),
    'purchases': (
        'purchase_id TEXT PRIMARY KEY, supplier_id TEXT REFERENCES suppliers(supplier_id), '
        'product_id TEXT REFERENCES products(product_id), purchase_date TEXT, '
        'quantity_purchased INTEGER, unit_cost REAL, total_purchase_cost REAL',
        'Purchases.csv',
    ),
}
if DB.exists():
    DB.unlink()
con = sqlite3.connect(DB)
con.execute('PRAGMA foreign_keys=ON')
for table, (ddl, file) in spec.items():
    rows = list(csv.DictReader((DATA / file).open(encoding='utf-8-sig')))
    con.execute(f'CREATE TABLE {table} ({ddl})')
    placeholders = ','.join('?' for _ in rows[0])
    values = [list(row.values()) for row in rows]
    con.executemany(
        f'INSERT INTO {table} VALUES ({placeholders})',
        values,
    )

indexes = [
    'CREATE INDEX sales_date_idx ON sales(sale_date)',
    'CREATE INDEX sales_branch_idx ON sales(branch_id)',
    'CREATE INDEX sales_product_idx ON sales(product_id)',
]
for sql in indexes:
    con.execute(sql)
con.commit()
con.close()
print(f'Generated 10 CSV files, {len(sales):,} sales rows, and {DB}')
