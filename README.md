# 🏥 Hospital Appointment Booking API

A production-ready REST API built with **FastAPI + PostgreSQL** for managing hospital appointments.

---

## 🛠️ Tech Stack (Skills Demonstrated)

| Skill | Library/Tool | Purpose |
|-------|-------------|---------|
| **FastAPI** | `fastapi` | REST API framework, routing, docs |
| **Pydantic** | `pydantic v2` | Request/response validation & schemas |
| **SQLAlchemy** | `sqlalchemy` | ORM, database models, relationships |
| **PostgreSQL** | `psycopg2` | Production database |
| **Alembic** | `alembic` | Database migrations |
| **JWT Auth** | `python-jose` | Secure token-based auth |
| **Password Hashing** | `passlib[bcrypt]` | Secure password storage |
| **RBAC** | Custom middleware | Role-based access control |
| **CORS** | `fastapi.middleware` | Cross-origin resource sharing |
| **Env Config** | `python-dotenv` | Environment-based configuration |

---

## 📁 Project Structure

```
hospital-api/
├── app/
│   ├── main.py           # FastAPI app, middleware, router registration
│   ├── database.py       # DB engine, session, get_db dependency
│   ├── models.py         # SQLAlchemy models (User, Doctor, Patient, Appointment)
│   ├── schemas.py        # Pydantic schemas (request/response validation)
│   ├── routers/
│   │   ├── auth.py          # Register, Login, /me
│   │   ├── doctors.py       # Doctor profile, schedule management
│   │   ├── patients.py      # Patient profile CRUD
│   │   └── appointments.py  # Book, view, update, cancel appointments
│   └── utils/
│       └── auth.py          # JWT helpers, password hashing, role dependencies
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚡ Setup & Run

### 1. Clone & Install
```bash
git clone <your-repo-url>
cd hospital-api
pip install -r requirements.txt
```

### 2. Set Up PostgreSQL
```bash
# Create the database
psql -U postgres -c "CREATE DATABASE hospital_db;"
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env with your PostgreSQL credentials and secret key
```

### 4. Run the Server
```bash
uvicorn app.main:app --reload
```

### 5. View Auto-Generated Docs
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## 🔐 Authentication Flow

```
1. POST /auth/register   → Create account (patient/doctor/admin)
2. POST /auth/login      → Get JWT token
3. Add header: Authorization: Bearer <token>
4. Access protected routes based on role
```

---

## 📋 API Endpoints

### Auth
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| POST | `/auth/register` | Public | Register new user |
| POST | `/auth/login` | Public | Login, get JWT |
| GET  | `/auth/me` | Any logged-in | Get own user info |

### Doctors
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| POST | `/doctors/profile` | Doctor | Create doctor profile |
| PATCH | `/doctors/profile` | Doctor | Update own profile |
| GET | `/doctors/` | Public | List all doctors (filter by specialization) |
| GET | `/doctors/{id}` | Public | Get doctor details |
| POST | `/doctors/schedule` | Doctor | Add available time slot |
| GET | `/doctors/{id}/schedule` | Public | View doctor's schedule |
| DELETE | `/doctors/schedule/{id}` | Doctor | Remove a time slot |

### Patients
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| POST | `/patients/profile` | Patient | Create patient profile |
| GET | `/patients/me` | Patient | View own profile |
| PATCH | `/patients/me` | Patient | Update own profile |
| GET | `/patients/` | Admin | List all patients |

### Appointments
| Method | Endpoint | Access | Description |
|--------|----------|--------|-------------|
| POST | `/appointments/` | Patient | Book appointment |
| GET | `/appointments/my` | Patient/Doctor | View own appointments |
| GET | `/appointments/{id}` | Patient/Doctor | View one appointment |
| PATCH | `/appointments/{id}` | Patient/Doctor | Update status/notes |
| DELETE | `/appointments/{id}` | Patient/Doctor | Cancel appointment |
| GET | `/appointments/` | Admin | View all appointments |

---

## 🗄️ Database Schema

```
Users ──── Doctor ──── DoctorSchedule
  │
  └──── Patient ──── Appointment ──── Doctor
```

### Roles & Permissions
- **Patient**: Book/cancel appointments, manage own profile
- **Doctor**: Manage schedule, confirm/complete appointments, add notes
- **Admin**: Full access to all records

---

## 🧪 Testing with Postman

1. Import the endpoints from `/docs`
2. Register a patient: `POST /auth/register` with `role: "patient"`
3. Register a doctor: `POST /auth/register` with `role: "doctor"`
4. Login as doctor → create profile → add schedule slots
5. Login as patient → create profile → book appointment
6. Login as doctor → confirm appointment → mark completed

---

## 📦 Key Features

- ✅ JWT Authentication with role-based access control
- ✅ Double-booking prevention
- ✅ Doctor availability management
- ✅ Appointment status lifecycle (pending → confirmed → completed/cancelled)
- ✅ Input validation via Pydantic
- ✅ Auto-generated Swagger docs at `/docs`
- ✅ PostgreSQL with SQLAlchemy ORM
- ✅ Environment-based configuration
