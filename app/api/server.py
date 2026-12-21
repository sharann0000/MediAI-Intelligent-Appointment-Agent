from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.agents.graph import appointment_graph
from app.database.client import get_supabase_client
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="MediAI Appointment Agent API",
    description="API for the MediAI LangGraph appointment assistant",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Development only
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
security = HTTPBearer()


@app.get("/")
def health_check():
    return {
        "success": True,
        "message": "MediAI Appointment Agent API is running"
    }

class ChatRequest(BaseModel):
    session_id: str
    message: str


@app.post("/chat")
def chat(
    request: ChatRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    access_token = credentials.credentials

    try:
        supabase = get_supabase_client()

        auth_response = supabase.auth.get_user(access_token)

        if not auth_response.user:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token"
            )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Authentication failed. Please sign in again."
        )

    config = {
        "configurable": {
            "thread_id": request.session_id
        }
    }

    result = appointment_graph.invoke(
        {"patient_message": request.message},
        config=config
    )

    return {
        "success": True,
        "response": result["response"],
        "specialty": result.get("specialty"),
        "emergency_flag": result.get("emergency_flag", False),
        "booking_status": result.get("booking_status", "not_booked"),
        "missing_fields": result.get("missing_fields", [])
    }
