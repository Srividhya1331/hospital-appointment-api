from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime,
    ForeignKey, Text, Enum as SAEnum, Date, Time
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class UserRole(str, enum.Enum):
    patient = "patient"
    doctor  = "doctor"
    admin   = "admin"


class AppointmentStatus(str, enum.Enum):
    pending   = "pending"
    confirmed = "confirmed"
    cancelled = "cancelled"
    completed = "completed"


class Specialization(str, enum.Enum):
    general      = "General Medicine"
    cardiology   = "Cardiology"
    dermatology  = "Dermatology"
    neurology    = "Neurology"
    orthopedics  = "Orthopedics"
    pediatrics   = "Pediatrics"
    psychiatry   = "Psychiatry"


# ─── User (base account for all roles) ───────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id              = Column(Integer, primary_key=True, index=True)
    full_name       = Column(String(100), nullable=False)
    email           = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role            = Column(SAEnum(UserRole), default=UserRole.patient, nullable=False)
    is_active       = Column(Boolean, default=True)
    created_at      = Column(DateTime(timezone=True), server_default=func.now())

    doctor_profile  = relationship("Doctor", back_populates="user", uselist=False)
    patient_profile = relationship("Patient", back_populates="user", uselist=False)


# ─── Doctor ───────────────────────────────────────────────────────────────────

class Doctor(Base):
    __tablename__ = "doctors"

    id             = Column(Integer, primary_key=True, index=True)
    user_id        = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    specialization = Column(SAEnum(Specialization), nullable=False)
    license_number = Column(String(50), unique=True, nullable=False)
    experience_yrs = Column(Integer, default=0)
    bio            = Column(Text, nullable=True)
    available      = Column(Boolean, default=True)

    user         = relationship("User", back_populates="doctor_profile")
    appointments = relationship("Appointment", back_populates="doctor")
    schedules    = relationship("DoctorSchedule", back_populates="doctor")


# ─── DoctorSchedule (available slots per day) ────────────────────────────────

class DoctorSchedule(Base):
    __tablename__ = "doctor_schedules"

    id         = Column(Integer, primary_key=True, index=True)
    doctor_id  = Column(Integer, ForeignKey("doctors.id"), nullable=False)
    day_of_week = Column(Integer, nullable=False)   # 0=Mon … 6=Sun
    start_time = Column(Time, nullable=False)
    end_time   = Column(Time, nullable=False)

    doctor = relationship("Doctor", back_populates="schedules")


# ─── Patient ──────────────────────────────────────────────────────────────────

class Patient(Base):
    __tablename__ = "patients"

    id           = Column(Integer, primary_key=True, index=True)
    user_id      = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    date_of_birth = Column(Date, nullable=True)
    blood_group  = Column(String(5), nullable=True)
    phone        = Column(String(15), nullable=True)
    address      = Column(Text, nullable=True)
    medical_notes = Column(Text, nullable=True)

    user         = relationship("User", back_populates="patient_profile")
    appointments = relationship("Appointment", back_populates="patient")


# ─── Appointment ─────────────────────────────────────────────────────────────

class Appointment(Base):
    __tablename__ = "appointments"

    id               = Column(Integer, primary_key=True, index=True)
    patient_id       = Column(Integer, ForeignKey("patients.id"), nullable=False)
    doctor_id        = Column(Integer, ForeignKey("doctors.id"), nullable=False)
    appointment_date = Column(Date, nullable=False)
    appointment_time = Column(Time, nullable=False)
    status           = Column(SAEnum(AppointmentStatus), default=AppointmentStatus.pending)
    reason           = Column(Text, nullable=True)
    notes            = Column(Text, nullable=True)       # doctor's notes after visit
    created_at       = Column(DateTime(timezone=True), server_default=func.now())
    updated_at       = Column(DateTime(timezone=True), onupdate=func.now())

    patient = relationship("Patient", back_populates="appointments")
    doctor  = relationship("Doctor", back_populates="appointments")
