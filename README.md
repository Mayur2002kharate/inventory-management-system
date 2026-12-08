# Inventory Management System

A Django-based inventory management application for maintaining product stock,
suppliers, customers, inward and outward movements, ledger records, dashboard
analytics, and GST documents.

The project includes a responsive Django web interface, Django REST Framework
APIs, Django Administration, automated tests, and an Android WebView app that
opens the deployed website.

**GitHub Repository:** https://github.com/Mayur2002kharate/inventory-management-system

## Academic Information

- | Student | Kharate Mayur Mahendra |
- | University | Amity University Online |
- | Enrollment Number | A9922524002227(el) |
- | Course | Bachelor of Computer Applications in Data Analytics |
- | Academic Year | 2024-2026 |

## Features

- User registration, login, logout, and password reset
- Product, category, supplier, customer, and company management
- Combined inward and outward stock movement entry
- Automatic stock quantity updates
- Server-side stock and category validation
- Low-stock and out-of-stock monitoring
- Searchable and paginated stock and ledger views
- Dashboard metrics and seven-day movement trends
- Quotation, proforma invoice, and GST tax invoice formats
- CGST/SGST and IGST calculation based on supply state
- Django REST Framework APIs with authentication
- Django Administration for staff users
- Android app wrapper with printing support

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Django 6.1.3 |
| Database | SQLite |
| API | Django REST Framework 3.18.3 |
| Frontend | Django templates, HTML, CSS, JavaScript |
| Spreadsheet support | openpyxl 3.1.5 |
| Android client | Java, Android WebView |
| Testing | Django TestCase |

## Screenshots

The project report and screenshots are available in the [Report](Report/)
directory.

| Page | Screenshot |
|---|---|
| Home | [01_home.png](Report/report_images/01_home.png) |
| Login | [02_login.png](Report/report_images/02_login.png) |
| Dashboard | [03_dashboard.png](Report/report_images/03_dashboard.png) |
| Stock | [04_stock.png](Report/report_images/04_stock.png) |
| Ledger | [05_ledger.png](Report/report_images/05_ledger.png) |
| Inward Movement | [06_movement_inward.png](Report/report_images/06_movement_inward.png) |
| Outward Movement | [07_movement_outward.png](Report/report_images/07_movement_outward.png) |
| Tax Invoice | [08_tax_invoice.png](Report/report_images/08_tax_invoice.png) |

## Project Structure

```text
inventory-management-system/
├── inventory/                  # Main Django application
│   ├── migrations/             # Database migrations
│   ├── static/                 # JavaScript and static assets
│   ├── templates/              # HTML templates
│   ├── models.py               # Inventory and transaction models
│   ├── movement_forms.py       # Inward and outward form sets
│   ├── movements.py            # Stock movement views
│   ├── ledger.py               # Ledger and document generation
│   ├── dashboard.py            # Dashboard analytics
│   ├── stock.py                # Stock search and filtering
│   ├── serializers.py          # REST serializers
│   ├── views.py                # REST view sets
│   └── tests.py                # Django automated tests
├── inventory_management/       # Django project configuration
├── apk file/                   # Android WebView application
├── Report/                     # Project report and screenshots
├── db.sqlite3                  # SQLite database
├── manage.py
└── requirements.txt
```

## Prerequisites

- Python 3.12 or later
- pip
- Virtual environment support

## Local Installation

### 1. Clone the repository

```bash
git clone https://github.com/Mayur2002kharate/inventory-management-system.git
cd inventory-management-system
```

### 2. Create and activate a virtual environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Create an administrator account

```bash
python manage.py createsuperuser
```

### 6. Run the development server

```bash
python manage.py runserver
```

Open:

- Application: http://127.0.0.1:8000/
- Login: http://127.0.0.1:8000/login/
- Admin: http://127.0.0.1:8000/admin/

## Environment Configuration

Environment variables can be used to configure deployment behavior.

| Variable | Description | Default |
|---|---|---|
| `DJANGO_DEPLOYMENT` | Enables production security settings | `False` |
| `DJANGO_SECRET_KEY` | Django secret key | Development key when deployment mode is off |
| `DJANGO_DEBUG` | Enables Django debug mode | `True` outside deployment mode |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hosts | `127.0.0.1,localhost,testserver` |
| `DJANGO_EMAIL_BACKEND` | Django email backend | Console backend in debug mode |
| `DJANGO_EMAIL_HOST` | SMTP host | Empty |
| `DJANGO_EMAIL_PORT` | SMTP port | `587` |
| `DJANGO_EMAIL_HOST_USER` | SMTP username | Empty |
| `DJANGO_EMAIL_HOST_PASSWORD` | SMTP password | Empty |
| `DJANGO_EMAIL_USE_TLS` | Enables SMTP TLS | `True` |
| `DJANGO_DEFAULT_FROM_EMAIL` | Default sender address | `noreply@example.com` |

Production deployments should set `DJANGO_DEPLOYMENT=True`,
`DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, and the SMTP settings.

## Main Routes

| Route | Description |
|---|---|
| `/` | Home page |
| `/dashboard/` | Inventory dashboard |
| `/stock/` | Stock search and overview |
| `/ledger/` | Inward and outward ledger |
| `/movement/` | Combined stock movement page |
| `/inward/` | Redirect to the inward movement page |
| `/outward/` | Redirect to the outward movement page |
| `/login/` | Login |
| `/register/` | Registration |
| `/forgot-password/` | Password reset |
| `/admin/` | Django Administration |

## REST API

The REST API uses token or session authentication.

| Endpoint | Description |
|---|---|
| `/api/categories/` | Category CRUD |
| `/api/suppliers/` | Supplier CRUD |
| `/api/customers/` | Customer CRUD |
| `/api/products/` | Product CRUD |
| `/api/products/low_stock/` | Low-stock products |
| `/api/users/` | Read-only user list |
| `/api/reports/` | Inventory summary |
| `/api/auth/token/` | Obtain an authentication token |

Obtain a token:

```bash
curl -X POST http://127.0.0.1:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"USERNAME","password":"PASSWORD"}'
```

Use the token in an authenticated request:

```bash
curl http://127.0.0.1:8000/api/products/ \
  -H "Authorization: Token YOUR_TOKEN"
```

All REST API view sets require authentication.

## Stock Workflow

1. Select inward or outward movement.
2. Choose the date and supplier or customer.
3. Add one or more product lines.
4. For inward movements, enter the received quantity.
5. For outward movements, enter the quantity and rate.
6. Save the document.

Stock quantities are adjusted transactionally:

- Inward items increase product quantity.
- Outward items decrease product quantity.
- Editing movement items recalculates the stock difference.
- Deleting an inward item rejects deletion if units are already consumed.
- Deleting an outward item restores stock.
- Outward quantities cannot exceed the available product quantity.

## GST Documents

Outward documents calculate tax using:

- **CGST/SGST:** Seller state and customer place of supply are identical.
- **IGST:** Seller state and customer place of supply differ.
- **GST:** Used when the tax mode cannot be determined conclusively.

Supported outward document types are:

- Quotation
- Proforma Invoice
- Tax Invoice

## Testing

Run the Django system check:

```bash
python manage.py check
```

Run the complete test suite:

```bash
python manage.py test
```

Run only the inventory application tests:

```bash
python manage.py test inventory
```

The project currently contains 35 inventory tests covering document numbering,
stock updates, stock validation, GST calculations, login protection,
administration behavior, ledger filtering, dashboard access, and movement edits.

## Android Application

The Android app is in [apk file](apk%20file/). It uses a native Java WebView to
open the deployed Django site and replaces JavaScript printing with Android's
A4 print service.

Build requirements:

- Android SDK 35
- Android build tools 35.0.0
- Java JDK
- `ANDROID_SDK_ROOT` or `ANDROID_HOME`

From Windows PowerShell:

```powershell
cd "apk file"
.\build-apk.ps1
```

The script builds, aligns, and signs `InventoryManagement.apk` using the local
Android debug keystore.

Before distribution, update the `APP_URL` value in
[MainActivity.java](apk%20file/src/com/mayur/inventoryapp/MainActivity.java)
and replace the debug signing configuration with a secure release signing
configuration.

## Deployment Notes

Before deploying:

1. Set `DJANGO_DEPLOYMENT=True`.
2. Set a strong `DJANGO_SECRET_KEY`.
3. Configure `DJANGO_ALLOWED_HOSTS`.
4. Set `DJANGO_DEBUG=False`.
5. Configure SMTP email settings.
6. Collect static files:

   ```bash
   python manage.py collectstatic
   ```

7. Apply migrations:

   ```bash
   python manage.py migrate
   ```

8. Create or verify the administrator account.

The included SQLite database is suitable for development or a small
single-instance deployment. Production systems with concurrent writes or
multiple application instances may require a production database and an external
media/static-file strategy.

## Project Report

The detailed academic project report is available at:

- [Inventory_Management_System_Project_Report.docx](Report/Inventory_Management_System_Project_Report.docx)

## Limitations

- No warehouse or storage-location level tracking
- No inventory transfer workflow
- No purchase/sales return workflow
- No formal audit history for every field change
- No external GST filing integration
- No organization-level tenant isolation
- No production-scale database configuration
- No dedicated native inventory mobile interface

## License

This project is licensed under the [MIT License](LICENSE).
