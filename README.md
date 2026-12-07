# Anil Estate Flour Mill – Automated Manufacturing and Business Intelligence Platform

Django 5.2 web application. Needs Python 3.10 or newer.

## Run it (Windows, VS Code terminal)

    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py seed_demo        (optional sample data)
    python manage.py runserver

Open http://127.0.0.1:8000 and log in with the user you created.
On macOS/Linux activate with `source venv/bin/activate`.

## Use MySQL instead of SQLite

Use a MySQL 8.0.11+ server. The MariaDB 10.4 bundled with XAMPP is too old for Django 5.2.

1. In MySQL: `CREATE DATABASE flourmill_db CHARACTER SET utf8mb4;`
2. `pip install mysqlclient`
3. In PowerShell, in the same terminal you run Django from:

        $env:DB_ENGINE="mysql"
        $env:DB_USER="root"
        $env:DB_PASSWORD="your-password"
        $env:DB_PORT="3306"

4. `python manage.py migrate`, then `createsuperuser` again.

## Modules

| Module | App | What it does |
|---|---|---|
| Raw Material Management | rawmaterials | Materials, suppliers, purchases |
| Production Management | production | Batches, output, wastage, yield % |
| Product Management | products | Pack sizes, price, GST |
| Inventory Tracking | inventory | Live stock, ledger, adjustments |
| Customer Management | customers | Details and order history |
| Billing & Sales | sales | Orders, invoices, part payments |
| Reports | reports | Sales, purchases, production, dues, CSV |
| Dashboard | core | KPIs, monthly sales, top products, stock forecast |

## How the automation works

- Purchase: raw material stock goes up.
- Production batch: raw material goes down, finished packs go up.
- Invoice: finished packs go down.
- Every change is written to the stock ledger by `inventory/services.py`.

Purchases, batches and invoices cannot be edited after saving. Correct stock with Inventory > Adjust stock.
(An adjustment fixes stock only, not the original purchase or sales figures.)

## Before using it for the real business

This is set up for development: change SECRET_KEY, set DEBUG = False and ALLOWED_HOSTS,
and confirm the GST rate and invoice fields with your accountant.

## Tests

    python manage.py test
