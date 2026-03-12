# HRMS Lite — Backend

A web-based HRMS (Human Resource Management System) backend that allows an admin to manage employee records and track daily attendance. Built as a RESTful API service designed to be consumed by a separate frontend application.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.11+ |
| Framework | FastAPI 0.115 |
| ORM | SQLAlchemy 2.0 (mapped column syntax) |
| Database | PostgreSQL via Supabase |
| Validation | Pydantic v2 with email-validator |
| Config | pydantic-settings (reads `.env`) |
| Server | Uvicorn (ASGI) |

## Project Structure

```
LMS-LITE-BE/
├── app/
│   ├── api/
│   │   ├── employees.py      # Employee CRUD endpoints
│   │   └── attendance.py     # Attendance management endpoints
│   ├── db/
│   │   └── session.py        # SQLAlchemy engine, session, Base
│   ├── models/
│   │   ├── employee.py       # Employee ORM model
│   │   └── attendance.py     # Attendance ORM model
│   ├── schemas/
│   │   ├── employee.py       # Pydantic request/response schemas
│   │   └── attendance.py     # Attendance request/response schemas
│   ├── config.py             # App settings (reads .env)
│   └── main.py               # FastAPI app, CORS, error handlers
├── .env                       # Environment variables (not committed)
├── .env.example               # Template for .env
├── requirements.txt
└── README.md
```

## Steps to Run the Project Locally

### 1. Prerequisites

- Python 3.11 or higher installed
- A Supabase project with a PostgreSQL database (or any PostgreSQL instance)

### 2. Clone and enter the project directory

```bash
cd LMS-LITE-BE
```

### 3. Create and activate a virtual environment

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Copy the example file and fill in your database credentials:

```bash
cp .env.example .env
```

Edit `.env` and set the `DATABASE_URL` to your Supabase PostgreSQL connection string.
You can find this in: **Supabase Dashboard > Project Settings > Database > Connection string > URI**

```
DATABASE_URL=postgresql://postgres:<your-password>@db.<your-project-ref>.supabase.co:5432/postgres
```

### 6. Start the server

```bash
uvicorn app.main:app --reload
```

The API will be available at **http://localhost:8000**. Database tables are created automatically on first startup.

### 7. Verify

Open http://localhost:8000 in a browser — you should see:

```json
{ "status": "healthy", "app": "HRMS Lite" }
```

Interactive API docs are available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Employee APIs

| Method | Endpoint | Description | Success | Error |
|--------|------------------------------|-------------------------------------|---------|-------------|
| GET | `/api/employees` | List all employees | 200 | — |
| GET | `/api/employees/{employeeId}` | Get a single employee | 200 | 404 |
| POST | `/api/employees` | Create a new employee | 201 | 400, 409 |
| DELETE | `/api/employees/{employeeId}` | Delete employee + attendance records | 204 | 404 |

### Attendance APIs

| Method | Endpoint | Description | Success | Error |
|--------|----------------------------------------|--------------------------------------------------|---------|-------------|
| GET | `/api/attendance` | List all records (filter: `?date=`, `?employeeId=`) | 200 | — |
| GET | `/api/attendance/employee/{employeeId}` | List attendance for a specific employee | 200 | — |
| POST | `/api/attendance` | Mark attendance for an employee | 201 | 400, 404, 409 |

## Data Schemas

### Employee

```json
{
  "employeeId": "EMP001",
  "fullName": "John Doe",
  "email": "john@company.com",
  "department": "Engineering"
}
```

### AttendanceRecord

```json
{
  "employeeId": "EMP001",
  "employeeName": "John Doe",
  "date": "2026-03-13",
  "status": "Present"
}
```

### Error Response

All errors return a consistent format:

```json
{
  "message": "Human-readable error message"
}
```

## Validation Rules

| Field | Rules |
|------------|-------------------------------------------------------|
| employeeId | Required, unique across employees, max 50 characters |
| fullName | Required, non-empty, max 150 characters |
| email | Required, must be a valid email format, unique |
| department | Required, non-empty, max 100 characters |
| date | Required, must be valid `YYYY-MM-DD` format |
| status | Required, must be exactly `"Present"` or `"Absent"` |

## Error Handling

| HTTP Code | When |
|-----------|--------------------------------------------------------------|
| 400 | Missing required fields, invalid email, or bad input format |
| 404 | Employee not found |
| 409 | Duplicate employeeId or duplicate attendance (same employee + same date) |
| 500 | Unexpected server error (safe message, no internals leaked) |

## Assumptions and Limitations

- **Single admin user** — there is no authentication or authorization. The API assumes all requests come from a trusted admin.
- **No update/edit endpoints** — employee records can only be created and deleted, not modified, as per the requirements.
- **Attendance is immutable** — once marked for an employee on a date, attendance cannot be changed or deleted independently. Deleting the employee removes all their attendance via cascade.
- **One attendance record per employee per date** — the system enforces a unique constraint on the (employee, date) combination and returns 409 if you try to mark attendance twice for the same day.
- **No pagination** — list endpoints return all records. This is suitable for the expected scale of a lite HR tool but would need pagination for large datasets.
- **Tables auto-created on startup** — `Base.metadata.create_all()` runs on each server boot. For production with schema migrations, Alembic is included in dependencies but not configured.
- **CORS open to all origins** — configured with `allow_origins=["*"]` so the separately-hosted frontend can connect from any domain/port.
- **Supabase PostgreSQL** — the app uses standard SQLAlchemy with `psycopg2`, so any PostgreSQL instance works, not just Supabase.
