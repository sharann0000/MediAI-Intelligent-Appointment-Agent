
from fastapi import FastAPI
from pydantic import BaseModel
from app.agents.graph import appointment_graph
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.database.client import get_supabase_client

app = FastAPI(
    title="MediAI Appointment Agent API",
    description="API for the MediAI LangGraph appointment assistant",
    version="1.0.0"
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
        "specialty": result.get("specialty")
    }
