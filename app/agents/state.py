
from typing import TypedDict


class AppointmentState(TypedDict, total=False):

    # Conversation
    patient_message: str
    conversation_history: list[str]
    response: str

    # Patient request
    intent: str
    specialty: str
    consultation_reason: str

    # Appointment preferences
    appointment_date: str
    preferred_time: str

    # Patient information
    patient_name: str
    contact_number: str

    # Workflow management
    missing_fields: list[str]
    emergency_flag: bool
    booking_status: str
