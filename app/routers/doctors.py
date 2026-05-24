from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app import models, schemas
from app.utils.auth import get_current_user, require_doctor

router = APIRouter()


@router.post("/profile", response_model=schemas.DoctorResponse, status_code=201)
def create_doctor_profile(
    data: schemas.DoctorProfileCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_doctor),
):
    """Doctor creates their profile after registration."""
    if db.query(models.Doctor).filter(models.Doctor.user_id == current_user.id).first():
        raise HTTPException(status_code=400, detail="Doctor profile already exists")
    if db.query(models.Doctor).filter(models.Doctor.license_number == data.license_number).first():
        raise HTTPException(status_code=400, detail="License number already registered")

    doctor = models.Doctor(user_id=current_user.id, **data.model_dump())
    db.add(doctor)
    db.commit()
    db.refresh(doctor)
    return _build_doctor_response(doctor, current_user)


@router.get("/", response_model=List[schemas.DoctorResponse])
def list_doctors(
    specialization: Optional[str] = None,
    available: Optional[bool] = None,
    db: Session = Depends(get_db),
):
    """List all doctors. Optionally filter by specialization or availability."""
    query = db.query(models.Doctor).join(models.User)
    if specialization:
        query = query.filter(models.Doctor.specialization == specialization)
    if available is not None:
        query = query.filter(models.Doctor.available == available)
    doctors = query.all()
    return [_build_doctor_response(d, d.user) for d in doctors]


@router.get("/{doctor_id}", response_model=schemas.DoctorResponse)
def get_doctor(doctor_id: int, db: Session = Depends(get_db)):
    """Get a specific doctor's details."""
    doctor = db.query(models.Doctor).filter(models.Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return _build_doctor_response(doctor, doctor.user)


@router.patch("/profile", response_model=schemas.DoctorResponse)
def update_doctor_profile(
    data: schemas.DoctorProfileUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_doctor),
):
    """Doctor updates their own profile."""
    doctor = db.query(models.Doctor).filter(models.Doctor.user_id == current_user.id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor profile not found. Create it first.")

    for field, value in data.model_dump(exclude_none=True).items():
        setattr(doctor, field, value)
    db.commit()
    db.refresh(doctor)
    return _build_doctor_response(doctor, current_user)


# ─── Schedules ────────────────────────────────────────────────────────────────

@router.post("/schedule", response_model=schemas.ScheduleResponse, status_code=201)
def add_schedule(
    data: schemas.ScheduleCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_doctor),
):
    """Doctor adds an available time slot for a day of the week."""
    doctor = db.query(models.Doctor).filter(models.Doctor.user_id == current_user.id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Create your doctor profile first")
    if data.start_time >= data.end_time:
        raise HTTPException(status_code=400, detail="start_time must be before end_time")

    schedule = models.DoctorSchedule(doctor_id=doctor.id, **data.model_dump())
    db.add(schedule)
    db.commit()
    db.refresh(schedule)
    return schedule


@router.get("/{doctor_id}/schedule", response_model=List[schemas.ScheduleResponse])
def get_doctor_schedule(doctor_id: int, db: Session = Depends(get_db)):
    """Get all available time slots for a doctor."""
    doctor = db.query(models.Doctor).filter(models.Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doctor.schedules


@router.delete("/schedule/{schedule_id}", status_code=204)
def delete_schedule(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_doctor),
):
    """Doctor removes one of their time slots."""
    doctor = db.query(models.Doctor).filter(models.Doctor.user_id == current_user.id).first()
    schedule = db.query(models.DoctorSchedule).filter(
        models.DoctorSchedule.id == schedule_id,
        models.DoctorSchedule.doctor_id == doctor.id,
    ).first()
    if not schedule:
        raise HTTPException(status_code=404, detail="Schedule not found")
    db.delete(schedule)
    db.commit()


# ─── Helper ───────────────────────────────────────────────────────────────────

def _build_doctor_response(doctor: models.Doctor, user: models.User) -> dict:
    return {
        "id": doctor.id,
        "full_name": user.full_name,
        "email": user.email,
        "specialization": doctor.specialization,
        "experience_yrs": doctor.experience_yrs,
        "bio": doctor.bio,
        "available": doctor.available,
    }
