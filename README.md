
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
financial_backend/       # FastAPI Backend
├── app/
│   ├── core/            # Config, security, database, exceptions
│   ├── modules/
│   │   ├── users/       # User management
│   │   ├── auth/        # JWT authentication
│   │   ├── records/     # Financial records CRUD
│   │   └── dashboard/   # Analytics and trends
│   └── main.py          # Application entry point
├── tests/               # Backend test suite
└── requirements.txt     # Python dependencies

frontend/                # React + Vite Frontend
├── src/
│   ├── App.jsx          # Main application
│   ├── api.js           # API utilities
│   ├── index.css        # Styles
│   └── __tests__/       # Frontend tests
├── package.json         # Node dependencies
└── vite.config.js       # Vite configuration
```

## Default Login Credentials

On first startup, three users are automatically created with different role permissions:

| Role | Email | Password | Permissions |
|------|-------|----------|-------------|
| **ADMIN** | admin@example.com | admin123 | Full CRUD + user management |
| **ANALYST** | analyst@example.com | analyst123 | Create/update own records only |
| **VIEWER** | viewer@example.com | viewer123 | Read-only access |

**Important**: Change the default passwords in production!

Additionally, 10 dummy financial records are seeded (mix of income/expense, admin/analyst created) for testing CRUD operations.

## Setup Instructions

### Prerequisites

- Python 3.8+
- pip
- Node.js 16+ (for frontend)

### Backend Installation

1. **Navigate to backend folder:**
   ```bash
   cd financial_backend
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Configuration

Create a `.env` file in the `financial_backend/` directory:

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

## How to Run

### Backend (Development Mode)

```bash
cd financial_backend
uvicorn app.main:app --reload
```

The API will be available at: `http://127.0.0.1:8000`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the URL Vite prints (usually `http://127.0.0.1:5173`).

Set `VITE_API_BASE` in `frontend/.env` if the API is not on `http://127.0.0.1:8000`:
```env
VITE_API_BASE=http://127.0.0.1:8000
```

### Production Mode

```bash
cd financial_backend
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### API Documentation

Once running, access the interactive API documentation:

- **Swagger UI**: `http://127.0.0.1:8000/docs`
- **ReDoc**: `http://127.0.0.1:8000/redoc`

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

JWT access tokens are **stateless**: the server does not maintain a session or blocklist. Logging out means **removing the token** in the client (for example from `localStorage`). `POST /api/v1/auth/logout` returns **204 No Content**.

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
GET /api/v1/records?start_date=2024-01-01&end_date=2024-12-31&type=income&category=Salary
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
  "income_by_category": { "Salary": 50000.00 },
  "expenses_by_category": { "Rent": 12000.00, "Food": 8000.00 },
  "recent_activity": [...],
  "monthly_trend": [...],
  "weekly_trend": [...]
}
```

## Role-Based Access Control (RBAC)

| Role    | Permissions |
|---------|-------------|
| VIEWER  | Read-only: all records and dashboard (no writes) |
| ANALYST | Create/update **own** records only; list/get/dashboard scoped to **own** data; **cannot delete** |
| ADMIN   | Full record CRUD (including delete any record) + user management |

### Role Hierarchy

```
ADMIN > ANALYST > VIEWER
```

Higher roles inherit permissions from lower roles.

## Development

### Running Backend Tests

```bash
cd financial_backend
pytest -q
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


