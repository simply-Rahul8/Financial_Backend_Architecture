# Financial Backend API

A production-ready financial backend system built with **Python + FastAPI + SQLModel + JWT Auth + RBAC**.

## Features

- **User & Role Management**: JWT-based authentication with role-based access control (RBAC)
- **Financial Records**: Complete CRUD operations with advanced filtering, pagination, and sorting
- **Dashboard**: Aggregated insights with interactive charts (Chart.js), trends, and summaries
- **Enhanced Frontend UI**: Modern React UI with toast notifications, role badges, responsive design, loading states, and modals
- **Security**: Password hashing with bcrypt, JWT tokens, middleware-based RBAC
- **Validation**: Pydantic models with comprehensive validation
- **Error Handling**: Custom exception handlers with clear error messages
- **Testing**: Comprehensive backend (pytest) and frontend (Vitest) test suites
- **Data Seeding**: Automatic seeding of all three role users and dummy financial records

## Project Structure

```
app/
├── core/
│   ├── config.py          # Application configuration
│   ├── security.py        # Password hashing utilities
│   ├── database.py        # Database engine and session
│   └── exceptions.py      # Custom exceptions and handlers
├── modules/
│   ├── users/
│   │   ├── models.py      # User models and schemas
│   │   ├── schemas.py     # Pydantic schemas
│   │   ├── service.py     # Business logic
│   │   ├── controller.py  # Request handling
│   │   └── routes.py      # API endpoints
│   ├── auth/
│   │   ├── jwt.py         # JWT token utilities
│   │   ├── dependencies.py # Auth dependencies
│   │   └── routes.py      # Login/logout endpoints
│   ├── records/
│   │   ├── models.py      # Financial record models
│   │   ├── schemas.py     # Pydantic schemas
│   │   ├── service.py     # Business logic
│   │   ├── controller.py  # Request handling
│   │   └── routes.py      # API endpoints
│   └── dashboard/
│       ├── service.py     # Dashboard business logic
│       ├── controller.py  # Request handling
│       └── routes.py      # API endpoints
└── main.py                # Application entry point
```

## Default Login Credentials

The following users are automatically seeded on startup if they don't exist:

### Admin User
- **Email:** admin@example.com
- **Password:** admin123
- **Role:** ADMIN - Full CRUD + user management

### Analyst User
- **Email:** analyst@example.com
- **Password:** analyst123
- **Role:** ANALYST - Can create/update own records only

### Viewer User
- **Email:** viewer@example.com
- **Password:** viewer123
- **Role:** VIEWER - Read-only access to all records and dashboard

## Setup Instructions

### Prerequisites

- Python 3.8+
- pip

### Installation

1. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

2. **Activate the virtual environment:**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Configuration

The application uses environment variables for configuration. Create a `.env` file in the root directory:

```env
# Application
APP_NAME="Financial Backend API"
DEBUG=false

# Database
DATABASE_URL="sqlite:///./financial_backend.db"

# Security
SECRET_KEY="your-secret-key-change-in-production"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Default Admin
ADMIN_EMAIL="admin@example.com"
ADMIN_PASSWORD="admin123"
```

### Database Support

The application uses SQLModel which supports multiple database backends:

- **SQLite** (default): `sqlite:///./financial_backend.db`
- **PostgreSQL**: `postgresql://user:password@localhost/dbname`
- **MySQL**: `mysql+pymysql://user:password@localhost/dbname`

**Note**: The dashboard monthly/weekly trend queries use database-specific date functions. For PostgreSQL, you may need to adjust the `strftime` calls in `app/modules/dashboard/service.py` to use `TO_CHAR` instead.

## How to Run

### Development Mode

```bash
uvicorn app.main:app --reload
```

The API will be available at: `http://127.0.0.1:8001`

### Minimal frontend (visibility / testing)

A small **React (Vite)** UI lives in the repository `frontend/` folder (sibling of `financial_backend/`). It is for local testing only—not a production UI.

1. **Install and run the API** (see above), default `http://127.0.0.1:8001`.

2. **Install and run the frontend:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   Open the URL Vite prints (usually `http://127.0.0.1:5173`). Set `VITE_API_BASE` in `frontend/.env` if the API is not on `http://127.0.0.1:8000`.

3. Log in with the same credentials you use for the API (e.g. seeded admin from `ADMIN_EMAIL` / `ADMIN_PASSWORD`). The UI stores the JWT in `localStorage` and sends `Authorization: Bearer <token>` on requests.

### Production Mode

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8001
```

### API Documentation

Once running, access the interactive API documentation:

- **Swagger UI**: `http://127.0.0.1:8001/docs`
- **ReDoc**: `http://127.0.0.1:8001/redoc`

## API Documentation

### Authentication

#### Login
```http
POST /api/v1/auth/login
Content-Type: application/x-www-form-urlencoded

username=admin@example.com&password=admin123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### Logout (client-side only)

JWT access tokens are **stateless**: the server does not maintain a session or blocklist. Logging out means **removing the token** in the client (for example from `localStorage`). `POST /api/v1/auth/logout` returns **204 No Content** and does not invalidate the token.

```http
POST /api/v1/auth/logout
Authorization: Bearer <token>
```

### Users

#### Create User (Admin only)
```http
POST /api/v1/users
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "password123",
  "role": "analyst",
  "is_active": true
}
```

#### List Users (Admin only)
```http
GET /api/v1/users?skip=0&limit=100
Authorization: Bearer <admin_token>
```

#### Get Current User Profile
```http
GET /api/v1/users/me
Authorization: Bearer <token>
```

#### Get User by ID (Admin only)
```http
GET /api/v1/users/{user_id}
Authorization: Bearer <admin_token>
```

#### Update User (Admin only)
```http
PUT /api/v1/users/{user_id}
Authorization: Bearer <admin_token>
Content-Type: application/json

{
  "name": "Updated Name",
  "role": "viewer"
}
```

#### Delete User (Admin only)
```http
DELETE /api/v1/users/{user_id}
Authorization: Bearer <admin_token>
```

#### Change Password
```http
POST /api/v1/users/me/change-password
Authorization: Bearer <token>
Content-Type: application/json

{
  "current_password": "oldpassword",
  "new_password": "newpassword123"
}
```

### Financial Records

#### Create Record (Analyst/Admin)
```http
POST /api/v1/records
Authorization: Bearer <token>
Content-Type: application/json

{
  "amount": 1000.00,
  "type": "income",
  "category": "Salary",
  "date": "2024-01-15",
  "notes": "Monthly salary"
}
```

#### List Records (with filters)
```http
GET /api/v1/records?start_date=2024-01-01&end_date=2024-12-31&type=income&category=Salary&min_amount=100&max_amount=10000
Authorization: Bearer <token>
```

#### Get Record by ID
```http
GET /api/v1/records/{record_id}
Authorization: Bearer <token>
```

#### Update Record (Analyst: own records only; Admin: any)
```http
PUT /api/v1/records/{record_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "amount": 1200.00,
  "notes": "Updated notes"
}
```

#### Delete Record (Admin only)
```http
DELETE /api/v1/records/{record_id}
Authorization: Bearer <admin_token>
```

#### Get Categories
```http
GET /api/v1/records/categories
Authorization: Bearer <token>
```

### Dashboard

#### Full Dashboard
```http
GET /api/v1/dashboard?start_date=2024-01-01&end_date=2024-12-31
Authorization: Bearer <token>
```

**Response:**
```json
{
  "summary": {
    "total_income": 50000.00,
    "total_expenses": 30000.00,
    "net_balance": 20000.00
  },
  "income_by_category": {
    "Salary": 50000.00
  },
  "expenses_by_category": {
    "Rent": 12000.00,
    "Food": 8000.00
  },
  "recent_activity": [...],
  "monthly_trend": [...],
  "weekly_trend": [...]
}
```

#### Summary Only
```http
GET /api/v1/dashboard/summary
Authorization: Bearer <token>
```

#### Category Totals
```http
GET /api/v1/dashboard/categories?type=expense
Authorization: Bearer <token>
```

#### Recent Activity
```http
GET /api/v1/dashboard/recent?limit=10
Authorization: Bearer <token>
```

#### Monthly Trend
```http
GET /api/v1/dashboard/trends/monthly?months=12
Authorization: Bearer <token>
```

#### Weekly Trend
```http
GET /api/v1/dashboard/trends/weekly?weeks=12
Authorization: Bearer <token>
```

## Role-Based Access Control (RBAC)

| Role    | Permissions |
|---------|-------------|
| VIEWER  | Read-only: all records and dashboard (no writes) |
| ANALYST | Create/update **own** records only; list/get/dashboard scoped to **own** data; **cannot delete** |
| ADMIN   | Full record CRUD (including delete any record) + user management |

RBAC is enforced in route dependencies (`require_role` / `require_analyst_or_higher` / `require_admin`) and again in the **service layer** (ownership and delete rules).

### Role Hierarchy

```
ADMIN > ANALYST > VIEWER
```

Higher roles inherit permissions from lower roles.

## Example Requests

### Using cURL

#### Login
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=admin123"
```

#### Create Record
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/records" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 1500.00,
    "type": "income",
    "category": "Freelance",
    "date": "2024-01-20",
    "notes": "Project payment"
  }'
```

#### Get Dashboard
```bash
curl "http://127.0.0.1:8000/api/v1/dashboard" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Using Python requests

```python
import requests

# Login
response = requests.post(
    "http://127.0.0.1:8000/api/v1/auth/login",
    data={"username": "admin@example.com", "password": "admin123"}
)
token = response.json()["access_token"]

# Create record
headers = {"Authorization": f"Bearer {token}"}
record = {
    "amount": 1500.00,
    "type": "income",
    "category": "Freelance",
    "date": "2024-01-20",
    "notes": "Project payment"
}
response = requests.post(
    "http://127.0.0.1:8000/api/v1/records",
    headers=headers,
    json=record
)

# Get dashboard
response = requests.get(
    "http://127.0.0.1:8000/api/v1/dashboard",
    headers=headers
)
print(response.json())
```

## Error Responses

The API returns standardized error responses:

```json
{
  "detail": "Error message"
}
```

### HTTP Status Codes

| Code | Description |
|------|-------------|
| 200  | OK |
| 201  | Created |
| 204  | No Content |
| 400  | Bad Request |
| 401  | Unauthorized |
| 403  | Forbidden |
| 404  | Not Found |
| 409  | Conflict |
| 500  | Internal Server Error |

## Default Login Credentials

On first startup, three users are automatically created with different role permissions:

| Role | Email | Password | Permissions |
|------|-------|----------|-------------|
| **ADMIN** | admin@example.com | admin123 | Full CRUD + user management |
| **ANALYST** | analyst@example.com | analyst123 | Create/update own records only |
| **VIEWER** | viewer@example.com | viewer123 | Read-only access |

**Important**: Change the default passwords in production!

Additionally, 10 dummy financial records are seeded (mix of income/expense, admin/analyst created) for testing CRUD operations.

## Development

### Running Backend Tests

The project includes a comprehensive test suite covering authentication, user management, records CRUD, dashboard, and RBAC.

```bash
# Run all tests
pytest -q

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_auth.py
pytest tests/test_users.py
pytest tests/test_records.py
pytest tests/test_dashboard.py
pytest tests/test_rbac.py

# Run with coverage report
pytest --cov=app --cov-report=term-missing
```

### Running Frontend Tests

```bash
cd frontend
npm test
```

### Test Coverage

The test suite covers:

- **Authentication**: Login/logout, token validation, inactive users, token expiry
- **User Management**: CRUD operations, role-based access, password changes
- **Financial Records**: CRUD with ownership rules, filtering, pagination
- **Dashboard**: All endpoints, SQL aggregations, date filters, trends
- **RBAC**: Role hierarchy, permission inheritance, access control enforcement
- **Error Handling**: 400/401/403/404 responses
- **Frontend UI**: Component rendering, role-based visibility, form validation

## License

MIT License
