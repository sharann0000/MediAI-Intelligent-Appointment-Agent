
import json
from datetime import datetime
from zoneinfo import ZoneInfo

from app.agents.state import AppointmentState
from app.agents.llm import client
from config import GEMINI_MODEL


def understand_request(state: AppointmentState):

    today = datetime.now(
        ZoneInfo("Asia/Kolkata")
    ).date().isoformat()

    history = "\n".join(
        state.get("conversation_history", [])
    )

    prompt = f"""
You are MediAI, a hospital appointment assistant.

Today's date is {today}.

PREVIOUS CONVERSATION:
{history}

EXISTING APPOINTMENT DETAILS:
{json.dumps({
    "intent": state.get("intent"),
    "specialty": state.get("specialty"),
    "consultation_reason": state.get("consultation_reason"),
    "appointment_date": state.get("appointment_date"),
    "preferred_time": state.get("preferred_time"),
    "patient_name": state.get("patient_name"),
    "contact_number": state.get("contact_number")
})}

LATEST PATIENT MESSAGE:
{state.get("patient_message", "")}

TASK:
Extract appointment information from the latest message.

Rules:
1. Preserve previously collected information unless the
   patient explicitly changes it.
2. Understand short replies using conversation context.
3. Convert relative dates such as tomorrow into YYYY-MM-DD.
4. Recognize morning, afternoon and evening preferences.
5. Broken bones should map to Orthopedics.
6. Skin problems should map to Dermatology.
7. Heart problems should map to Cardiology.
8. Eye problems should map to Ophthalmology.
9. Dental problems should map to Dentistry.
10. Do not invent patient details.
11. Do not diagnose medical conditions.
12. A broken leg requires prompt medical assessment.
    Set emergency_flag true only when the message describes
    emergency warning signs or immediate danger.
13. Never claim an appointment has been booked.
14. If information is unavailable, use null.

Return ONLY valid JSON with these exact fields:

{{
    "intent": null,
    "specialty": null,
    "consultation_reason": null,
    "appointment_date": null,
    "preferred_time": null,
    "patient_name": null,
    "contact_number": null,
    "emergency_flag": false,
    "response": "A natural response to the patient"
}}
"""

    result = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config={
            "response_mime_type": "application/json"
        }
    )

    data = json.loads(result.text)

    # Preserve previously collected information.
    fields = [
        "intent",
        "specialty",
        "consultation_reason",
        "appointment_date",
        "preferred_time",
        "patient_name",
        "contact_number"
    ]

    updates = {}

    for field in fields:
        new_value = data.get(field)

        updates[field] = (
            new_value
            if new_value is not None
            else state.get(field)
        )

    updates["emergency_flag"] = bool(
        state.get("emergency_flag", False)
        or data.get("emergency_flag", False)
    )

    # Determine which appointment details are missing.
    required_fields = [
        "specialty",
        "consultation_reason",
        "appointment_date",
        "preferred_time"
    ]

    updates["missing_fields"] = [
        field
        for field in required_fields
        if not updates.get(field)
    ]

    # Never mark an appointment as booked at this stage.
    updates["booking_status"] = state.get(
        "booking_status", "not_booked"
    )

    updates["response"] = data.get(
        "response",
        "How can I help you with your appointment?"
    )

    # Update conversation history.
    updated_history = state.get(
        "conversation_history", []
    ).copy()

    updated_history.append(
        f"Patient: {state.get('patient_message', '')}"
    )

    updated_history.append(
        f"MediAI: {updates['response']}"
    )

    updates["conversation_history"] = updated_history

    return updates
