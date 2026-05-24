from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime, date, time
from app.models import UserRole, AppointmentStatus, Specialization


# ─── Auth ─────────────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: UserRole = UserRole.patient


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: UserRole


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Doctor ───────────────────────────────────────────────────────────────────

class DoctorProfileCreate(BaseModel):
    specialization: Specialization
    license_number: str = Field(..., min_length=5, max_length=50)
    experience_yrs: int = Field(0, ge=0, le=60)
    bio: Optional[str] = None


class DoctorProfileUpdate(BaseModel):
    bio: Optional[str] = None
    experience_yrs: Optional[int] = Field(None, ge=0, le=60)
    available: Optional[bool] = None


class DoctorResponse(BaseModel):
    id: int
    full_name: str
    email: str
    specialization: Specialization
    experience_yrs: int
    bio: Optional[str]
    available: bool

    model_config = {"from_attributes": True}


# ─── Schedule ─────────────────────────────────────────────────────────────────

class ScheduleCreate(BaseModel):
    day_of_week: int = Field(..., ge=0, le=6, description="0=Monday, 6=Sunday")
    start_time: time
    end_time: time


class ScheduleResponse(BaseModel):
    id: int
    day_of_week: int
    start_time: time
    end_time: time

    model_config = {"from_attributes": True}


# ─── Patient ──────────────────────────────────────────────────────────────────

class PatientProfileCreate(BaseModel):
    date_of_birth: Optional[date] = None
    blood_group: Optional[str] = Field(None, max_length=5)
    phone: Optional[str] = Field(None, max_length=15)
    address: Optional[str] = None
    medical_notes: Optional[str] = None


class PatientProfileUpdate(PatientProfileCreate):
    pass


class PatientResponse(BaseModel):
    id: int
    full_name: str
    email: str
    date_of_birth: Optional[date]
    blood_group: Optional[str]
    phone: Optional[str]
    address: Optional[str]

    model_config = {"from_attributes": True}


# ─── Appointment ─────────────────────────────────────────────────────────────

class AppointmentCreate(BaseModel):
    doctor_id: int
    appointment_date: date
    appointment_time: time
    reason: Optional[str] = None


class AppointmentUpdate(BaseModel):
    status: Optional[AppointmentStatus] = None
    notes: Optional[str] = None    # Doctor can add consultation notes


class AppointmentResponse(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    appointment_date: date
    appointment_time: time
    status: AppointmentStatus
    reason: Optional[str]
    notes: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}
