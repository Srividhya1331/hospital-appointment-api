from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import auth, doctors, patients, appointments

# Auto-create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Hospital Appointment Booking API",
    description="""
    A complete backend API for managing hospital appointments.

    ## Roles
    - **Patient** — register, book appointments, view history
    - **Doctor** — manage profile, schedules, confirm/complete appointments
    - **Admin** — full access to all records

    ## Auth
    1. Register via `POST /auth/register`
    2. Login via `POST /auth/login` → get JWT token
    3. Use token as `Bearer <token>` in Authorization header
    """,
    version="1.0.0",
    contact={"name": "Jana Srividhya", "email": "srividhyajana2004@gmail.com"},
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,         prefix="/auth",         tags=["Authentication"])
app.include_router(doctors.router,      prefix="/doctors",      tags=["Doctors"])
app.include_router(patients.router,     prefix="/patients",     tags=["Patients"])
app.include_router(appointments.router, prefix="/appointments", tags=["Appointments"])


@app.get("/", tags=["Health"])
def root():
    return {
        "status": "running",
        "project": "Hospital Appointment Booking API",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}
