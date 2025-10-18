# Supplier Marketplace & License Verification System (Backend)

This README covers backend setup from virtual environment, Dockerized PostgreSQL, migrations, to running the Flask API on Windows.

## Prerequisites
- Docker Desktop
- Python 3.10+ installed and available as `python` or `py`
- Command Prompt (CMD) or PowerShell

## 1) Create and Activate Virtual Environment
From the backend folder:

```
cd c:\Data\Full Stack\Project Supplier Marketplace & License Verification System\supplier_marketplace_backend
```

Create venv (use whichever command works on your machine):
```
python -m venv .venv
```
Or:
```
py -3 -m venv .venv
```

Activate venv:
- CMD:
```
.venv\Scripts\activate.bat
```
- PowerShell:
```
.\.venv\Scripts\Activate.ps1
```

Upgrade pip (recommended):
```
python -m pip install --upgrade pip
```

Install dependencies:
```
pip install -r requirements.txt
```

## 2) Configure Environment Variables
Edit `.env` in the backend folder if needed:
```
FLASK_ENV=development
SECRET_KEY=<generate-with-python-secrets>
DATABASE_URL=postgresql+psycopg://sm_user:sm_password@localhost:5432/supplier_marketplace
UPLOAD_FOLDER=uploads/licenses
MAX_CONTENT_LENGTH=16777216
JWT_SECRET_KEY=<optional, defaults to SECRET_KEY>
ADMIN_EMAIL=<set-your-admin-email>
ADMIN_PASSWORD=<set-a-strong-admin-password>
```
Generate a strong secret key (once Python is installed):
```
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## 3) Start Dockerized PostgreSQL
From the backend folder:
```
docker compose up -d
```
Check status:
```
docker compose ps
```
(Optional) View logs:
```
docker compose logs db --tail 50
```

## 4) Initialize and Apply Database Migrations
Ensure venv is active.

Initialize (only once, creates migrations folder):
```
python -m flask --app wsgi db init
```
Create migration:
```
python -m flask --app wsgi db migrate -m "initial tables"
```
Apply migration:
```
python -m flask --app wsgi db upgrade
```

If you pulled changes adding admin rejection support, add the new field:
```
python -m flask --app wsgi db migrate -m "add rejection_reason to suppliers"
python -m flask --app wsgi db upgrade
```

## 5) Run the Backend
Start the development server:
```
python -m flask --app wsgi run
```
The API is available at:
```
http://localhost:5000
```

## 6) Admin Auth (JWT)
Login to get a JWT access token:
```
curl -X POST -H "Content-Type: application/json" -d "{\"email\":\"<ADMIN_EMAIL>\",\"password\":\"<ADMIN_PASSWORD>\"}" http://localhost:5000/api/admin/login
```
Use the token in `Authorization: Bearer` for admin endpoints:
```
set TOKEN=<paste_token_here>
curl -H "Authorization: Bearer %TOKEN%" http://localhost:5000/api/admin/suppliers/pending
```

## 7) Workflow: Upload License → Approve → Add Product (CMD-friendly)
Upload license (choose ONE method):
- File upload (allowed: pdf, png, jpg, jpeg):
```
curl -X POST -F "license=@C:/path/to/license.pdf" http://localhost:5000/api/suppliers/1/upload_license
```
- URL upload (no local file required):
```
curl -X POST -H "Content-Type: application/json" -d "{\"license_url\":\"https://example.com/acme-license.pdf\"}" http://localhost:5000/api/suppliers/1/upload_license
```

Approve supplier (admin only, token required):
```
set TOKEN=<paste_token_here>
curl -X POST -H "Authorization: Bearer %TOKEN%" http://localhost:5000/api/admin/suppliers/1/approve
```
*   **Note**: A mock approval email will be logged to the console upon successful approval.

Reject supplier (admin only, token required):
```
set TOKEN=<paste_token_here>
curl -X POST -H "Content-Type: application/json" -H "Authorization: Bearer %TOKEN%" -d "{\"reason\":\"License invalid or expired\"}" http://localhost:5000/api/admin/suppliers/1/reject
```

List pending suppliers (admin only):
```
set TOKEN=<paste_token_here>
curl -H "Authorization: Bearer %TOKEN%" http://localhost:5000/api/admin/suppliers/pending
```

Add product (only when supplier is verified):
```
curl -X POST -H "Content-Type: application/json" -d "{\"title\":\"Sterile Syringe\",\"description\":\"Single-use, 5ml\",\"price\":12.50,\"stock\":100,\"image_url\":\"https://example.com/syringe.jpg\"}" http://localhost:5000/api/suppliers/1/products
```

List products:
```
curl http://localhost:5000/api/products
```

**J. Test Product Search and Filter Functionality**

*   **List all products (no filters):**
    ```bash
    curl http://localhost:5000/api/products
    ```

*   **Search for products by keyword (e.g., "syringe"):**
    ```bash
    curl "http://localhost:5000/api/products?q=syringe"
    ```

*   **Filter products by minimum price (e.g., products with price >= 10):**
    ```bash
    curl "http://localhost:5000/api/products?min_price=10"
    ```

*   **Filter products by maximum price (e.g., products with price <= 20):**
    ```bash
    curl "http://localhost:5000/api/products?max_price=20"
    ```

*   **Combine filters (e.g., products with "syringe" in the title, price between 5 and 15):**
    ```bash
    curl "http://localhost:5000/api/products?q=syringe&min_price=5&max_price=15"
    ```

## Notes
- Use CMD instructions if you prefer Command Prompt; PowerShell commands are provided as alternates.
- In CMD, prefer forward slashes for file paths in curl (e.g., `C:/path/to/file.pdf`).
- If `python` isn’t recognized, try `py`.
- If dependency installation fails, run `python -m pip install --upgrade pip` and retry.
- Keep `.env` and `.venv/` out of version control (add to `.gitignore`).