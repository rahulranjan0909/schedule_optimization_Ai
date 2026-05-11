from pydantic import BaseModel


class PatientRequest(BaseModel):
    patient_id: str
    patient_name: str
    modality: str
    symptoms: str
    age: int
    doctor_note: str
    duration_minutes: int
    preferred_day: str


class ClassifiedPatient(BaseModel):
    patient_id: str
    patient_name: str
    modality: str
    priority: str
    priority_score: int
    duration_minutes: int
    preferred_day: str


class SlotRequest(BaseModel):
    modality: str
    preferred_day: str
    duration_minutes: int


class BookingRequest(BaseModel):
    patient_name: str
    modality: str
    symptoms: str
    age: int
    doctor_note: str
    duration_minutes: int
    preferred_day: str
    start_time: str | None = None
