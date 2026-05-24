from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import models, schemas
from app.utils.auth import get_current_user, require_patient, require_admin

router = APIRouter()


@router.post("/profile", response_model=schemas.PatientResponse, status_code=201)
def create_patient_profile(
    data: schemas.PatientProfileCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_patient),
):
    """Patient creates their medical profile after registration."""
    if db.query(models.Patient).filter(models.Patient.user_id == current_user.id).first():
        raise HTTPException(status_code=400, detail="Patient profile already exists")

    patient = models.Patient(user_id=current_user.id, **data.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return _build_patient_response(patient, current_user)


@router.get("/me", response_model=schemas.PatientResponse)
def get_my_profile(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_patient),
):
    """Get the logged-in patient's profile."""
    patient = db.query(models.Patient).filter(models.Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found. Create one first.")
    return _build_patient_response(patient, current_user)


@router.patch("/me", response_model=schemas.PatientResponse)
def update_my_profile(
    data: schemas.PatientProfileUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_patient),
):
    """Patient updates their own profile."""
    patient = db.query(models.Patient).filter(models.Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Create your profile first")

    for field, value in data.model_dump(exclude_none=True).items():
        setattr(patient, field, value)
    db.commit()
    db.refresh(patient)
    return _build_patient_response(patient, current_user)


@router.get("/", response_model=List[schemas.PatientResponse])
def list_all_patients(
    db: Session = Depends(get_db),
    _: models.User = Depends(require_admin),
):
    """Admin only — list all patients."""
    patients = db.query(models.Patient).join(models.User).all()
    return [_build_patient_response(p, p.user) for p in patients]


# ─── Helper ───────────────────────────────────────────────────────────────────

def _build_patient_response(patient: models.Patient, user: models.User) -> dict:
    return {
        "id": patient.id,
        "full_name": user.full_name,
        "email": user.email,
        "date_of_birth": patient.date_of_birth,
        "blood_group": patient.blood_group,
        "phone": patient.phone,
        "address": patient.address,
    }
