from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from app.database import get_db
from app import models, schemas
from app.utils.auth import get_current_user, require_patient, require_doctor

router = APIRouter()


@router.post("/", response_model=schemas.AppointmentResponse, status_code=201)
def book_appointment(
    data: schemas.AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_patient),
):
    """Patient books an appointment with a doctor."""
    # Get patient profile
    patient = db.query(models.Patient).filter(models.Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=400, detail="Complete your patient profile first")

    # Validate doctor exists and is available
    doctor = db.query(models.Doctor).filter(
        models.Doctor.id == data.doctor_id,
        models.Doctor.available == True,
    ).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found or unavailable")

    # Prevent double-booking: same doctor, same date+time
    conflict = db.query(models.Appointment).filter(
        models.Appointment.doctor_id == data.doctor_id,
        models.Appointment.appointment_date == data.appointment_date,
        models.Appointment.appointment_time == data.appointment_time,
        models.Appointment.status.in_([
            models.AppointmentStatus.pending,
            models.AppointmentStatus.confirmed,
        ]),
    ).first()
    if conflict:
        raise HTTPException(status_code=409, detail="This slot is already booked")

    appointment = models.Appointment(
        patient_id=patient.id,
        doctor_id=data.doctor_id,
        appointment_date=data.appointment_date,
        appointment_time=data.appointment_time,
        reason=data.reason,
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


@router.get("/my", response_model=List[schemas.AppointmentResponse])
def get_my_appointments(
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    Patients see their own appointments.
    Doctors see appointments assigned to them.
    """
    if current_user.role == models.UserRole.patient:
        patient = db.query(models.Patient).filter(models.Patient.user_id == current_user.id).first()
        if not patient:
            return []
        query = db.query(models.Appointment).filter(models.Appointment.patient_id == patient.id)
    else:
        doctor = db.query(models.Doctor).filter(models.Doctor.user_id == current_user.id).first()
        if not doctor:
            return []
        query = db.query(models.Appointment).filter(models.Appointment.doctor_id == doctor.id)

    if status_filter:
        query = query.filter(models.Appointment.status == status_filter)

    return query.order_by(models.Appointment.appointment_date, models.Appointment.appointment_time).all()


@router.get("/{appointment_id}", response_model=schemas.AppointmentResponse)
def get_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Get a specific appointment. Only the involved patient/doctor can view it."""
    appointment = db.query(models.Appointment).filter(models.Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    _check_access(appointment, current_user, db)
    return appointment


@router.patch("/{appointment_id}", response_model=schemas.AppointmentResponse)
def update_appointment(
    appointment_id: int,
    data: schemas.AppointmentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """
    Doctor can confirm/complete and add notes.
    Patient can only cancel their own appointment.
    """
    appointment = db.query(models.Appointment).filter(models.Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    _check_access(appointment, current_user, db)

    # Role-based update rules
    if current_user.role == models.UserRole.patient:
        if data.status and data.status != models.AppointmentStatus.cancelled:
            raise HTTPException(status_code=403, detail="Patients can only cancel appointments")
        appointment.status = data.status or appointment.status
    else:
        # Doctor/admin can update status and add notes
        if data.status:
            appointment.status = data.status
        if data.notes is not None:
            appointment.notes = data.notes

    db.commit()
    db.refresh(appointment)
    return appointment


@router.delete("/{appointment_id}", status_code=204)
def cancel_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Cancel (soft-delete by status) an appointment."""
    appointment = db.query(models.Appointment).filter(models.Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    _check_access(appointment, current_user, db)

    if appointment.status == models.AppointmentStatus.completed:
        raise HTTPException(status_code=400, detail="Cannot cancel a completed appointment")

    appointment.status = models.AppointmentStatus.cancelled
    db.commit()


# ─── Admin: all appointments ─────────────────────────────────────────────────

@router.get("/", response_model=List[schemas.AppointmentResponse])
def list_all_appointments(
    appt_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Admin — view all appointments, optionally filtered by date."""
    if current_user.role != models.UserRole.admin:
        raise HTTPException(status_code=403, detail="Admin access required")
    query = db.query(models.Appointment)
    if appt_date:
        query = query.filter(models.Appointment.appointment_date == appt_date)
    return query.order_by(models.Appointment.appointment_date).all()


# ─── Helper ───────────────────────────────────────────────────────────────────

def _check_access(appointment: models.Appointment, user: models.User, db: Session):
    """Raise 403 if the user is not the patient, doctor, or admin for this appointment."""
    if user.role == models.UserRole.admin:
        return
    if user.role == models.UserRole.patient:
        patient = db.query(models.Patient).filter(models.Patient.user_id == user.id).first()
        if not patient or appointment.patient_id != patient.id:
            raise HTTPException(status_code=403, detail="Access denied")
    elif user.role == models.UserRole.doctor:
        doctor = db.query(models.Doctor).filter(models.Doctor.user_id == user.id).first()
        if not doctor or appointment.doctor_id != doctor.id:
            raise HTTPException(status_code=403, detail="Access denied")
