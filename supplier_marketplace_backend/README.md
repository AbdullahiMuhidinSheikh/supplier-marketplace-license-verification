# Supplier Marketplace & License Verification System

**Team:** Abdullahi Muhidin Sheikh & Sofia Wanjiku

A full-stack supplier marketplace application where suppliers upload licenses for verification before posting medical products. Includes a Flask + PostgreSQL backend and HTML/CSS/JS frontend.

---

## Features

### Core
- **Supplier Registration & Login** — suppliers register with company name/email and manage their accounts
- **License Upload & Verification** — suppliers upload licenses (PDF/PNG/JPG); admin reviews and approves/rejects
- **Product Management** — verified suppliers can list medical consumables with title, description, price, stock, category, and image
- **Product Marketplace** — public page showing only verified suppliers' products
- **Admin Dashboard (CMO)** — view pending suppliers, approve/reject licenses with mock email notifications

### Bonus
- **Search & Filter** — search products by keyword; filter by category and price range
- **Mock Email Notification** — console-logged email on supplier approval

---

## Tech Stack

| Layer    | Technology                     |
|----------|-------------------------------|
| Backend  | Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-JWT-Extended |
| Database | PostgreSQL 16 (Dockerized)     |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Auth     | JWT (admin), localStorage-based sessions (supplier) |

---

## Project Structure

```
supplier_marketplace_backend/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── config.py            # Configuration
│   ├── models.py            # Supplier & Product models
│   ├── routes.py            # API routes
│   ├── static/css/style.css # Shared stylesheet
│   └── templates/
│       ├── index.html       # Marketplace page
│       ├── supplier.html    # Supplier dashboard
│       └── admin.html       # Admin dashboard
├── migrations/              # Alembic DB migrations
├── uploads/                 # Uploaded license files
├── docker-compose.yml       # PostgreSQL container
├── requirements.txt         # Python dependencies
├── wsgi.py                  # WSGI entry point
└── README.md
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|---------|-------------|
| `POST` | `/api/suppliers/register` | Register a new supplier |
| `POST` | `/api/suppliers/login` | Supplier login (lookup by email) |
| `GET`  | `/api/suppliers/<id>` | Get supplier details |
| `POST` | `/api/suppliers/<id>/upload_license` | Upload license file or URL |
| `GET`  | `/api/suppliers/<id>/products` | List supplier's products |
| `POST` | `/api/suppliers/<id>/products` | Add product (verified only) |
| `GET`  | `/api/products` | List marketplace products (filters: `q`, `category`, `min_price`, `max_price`) |
| `POST` | `/api/admin/login` | Admin JWT login |
| `GET`  | `/api/admin/suppliers/pending` | List pending suppliers (admin) |
| `GET`  | `/api/admin/suppliers` | List all suppliers (admin) |
| `POST` | `/api/admin/suppliers/<id>/approve` | Approve supplier (admin) |
| `POST` | `/api/admin/suppliers/<id>/reject` | Reject supplier (admin) |

---

## Frontend Pages

| URL | Page | Description |
|-----|------|-------------|
| `/` | Marketplace | Browse verified products with search/filter |
| `/supplier` | Supplier Portal | Register, upload license, add products |
| `/admin` | Admin Panel | Login, review pending suppliers, approve/reject |

---

## Setup & Installation

### Prerequisites
- **Docker Desktop** (for PostgreSQL)
- **Python 3.10+**

### 1. Navigate to Project

```bash
cd supplier_marketplace_backend
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
```

Activate (PowerShell):
```powershell
.\.venv\Scripts\Activate.ps1
```

Activate (CMD):
```cmd
.venv\Scripts\activate.bat
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

Create a `.env` file (optional — defaults are provided):

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgresql+psycopg://sm_user:sm_password@localhost:5432/supplier_marketplace
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=admin123
```

### 5. Start PostgreSQL

```bash
docker compose up -d
```

### 6. Run Database Migrations

```bash
python -m flask --app wsgi db upgrade
```

### 7. Start the Server

```bash
python -m flask --app wsgi run
```

The application is now running at **http://localhost:5000**

---

## Usage Walkthrough

### 1. Register as a Supplier
- Go to **http://localhost:5000/supplier**
- Fill in company name and email → Register

### 2. Upload License
- On the supplier dashboard, upload a license file (PDF/PNG/JPG) or provide a URL
- Status changes to "Pending Review"

### 3. Admin Approves License
- Go to **http://localhost:5000/admin**
- Login with admin credentials (default: `admin@example.com` / `admin123`)
- View pending suppliers → Approve or Reject with reason
- Mock email notification is logged to the server console

### 4. Add Products
- Once approved, the supplier dashboard shows the "Add Product" form
- Fill in product details (title, price, stock, category, image URL)

### 5. Browse Marketplace
- Go to **http://localhost:5000**
- Browse all products from verified suppliers
- Use search bar, category filter, and price range to find products

---

## Default Admin Credentials

| Field    | Value              |
|----------|--------------------|
| Email    | admin@example.com  |
| Password | admin123           |

> Change these via environment variables for production.

---

## Database Tables

### suppliers
| Column           | Type         | Notes            |
|------------------|-------------|------------------|
| id               | Integer (PK) | Auto-increment   |
| company_name     | String(255)  | Required         |
| email            | String(255)  | Unique, required |
| license_url      | String(512)  | Nullable         |
| verified         | Boolean      | Default: false   |
| rejection_reason | String(512)  | Nullable         |
| created_at       | DateTime     | Auto-set         |

### products
| Column      | Type          | Notes                   |
|-------------|--------------|-------------------------|
| id          | Integer (PK)  | Auto-increment          |
| supplier_id | Integer (FK)  | References suppliers.id |
| title       | String(255)   | Required                |
| description | Text          | Nullable                |
| price       | Numeric(10,2) | Required                |
| stock       | Integer       | Default: 0              |
| image_url   | String(512)   | Nullable                |
| category    | String(100)   | Nullable                |
| created_at  | DateTime      | Auto-set                |

---

## Notes
- License files are saved to `uploads/licenses/`
- Only verified suppliers can add products
- Products from unverified suppliers are hidden from the marketplace
- The mock email notification prints to the server console on approval
- Product categories: Surgical Supplies, Diagnostic Equipment, PPE, Pharmaceuticals, Laboratory Supplies, Medical Devices, Consumables, Other
