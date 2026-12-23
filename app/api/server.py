
import logging

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel

from app.agents.graph import appointment_graph
from app.database.client import get_supabase_client


# --------------------------------------------------
# Logging
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("mediai_appointment_agent")


# --------------------------------------------------
# FastAPI application
# --------------------------------------------------

app = FastAPI(
    title="MediAI Appointment Agent API",
    description="API for the MediAI LangGraph appointment assistant",
    version="1.0.0",
)


# --------------------------------------------------
# CORS configuration
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# Authentication
# --------------------------------------------------

security = HTTPBearer(auto_error=False)


# --------------------------------------------------
# Request model
# --------------------------------------------------

class ChatRequest(BaseModel):
    session_id: str
    message: str


# --------------------------------------------------
# Health check
# --------------------------------------------------

@app.get("/")
def health_check():
    return {
        "success": True,
        "message": "MediAI Appointment Agent API is running",
    }


@app.get("/health")
def health():
    return {
        "success": True,
        "status": "healthy",
    }


# --------------------------------------------------
# Appointment Agent Chat
# --------------------------------------------------

@app.post("/chat")
def chat(
    request: ChatRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    logger.info(
        "Received appointment chat request. Session: %s",
        request.session_id,
    )

    # Validate request
    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty.",
        )

    # ----------------------------------------------
    # Authentication
    # ----------------------------------------------

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required. Please sign in.",
        )

    access_token = credentials.credentials

    try:
        supabase = get_supabase_client()

        auth_response = supabase.auth.get_user(access_token)

        if not auth_response.user:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token.",
            )

        user_id = auth_response.user.id

        logger.info(
            "Authentication successful for user: %s",
            user_id,
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception("Supabase authentication failed")

        raise HTTPException(
            status_code=401,
            detail="Authentication failed. Please sign in again.",
        )

    # ----------------------------------------------
    # LangGraph execution
    # ----------------------------------------------

    try:
        config = {
            "configurable": {
                "thread_id": request.session_id,
            }
        }

        result = appointment_graph.invoke(
            {
                "patient_message": request.message,
            },
            config=config,
        )

        agent_response = result.get("response")

        if not agent_response:
            logger.error(
                "LangGraph returned no response. Session: %s",
                request.session_id,
            )

            raise HTTPException(
                status_code=500,
                detail="The appointment agent generated no response.",
            )

        logger.info(
            "Appointment agent completed successfully. Session: %s",
            request.session_id,
        )

        # Return both response and reply for frontend compatibility
        return {
            "success": True,
            "response": agent_response,
            "reply": agent_response,
            "session_id": request.session_id,
            "specialty": result.get("specialty"),
            "emergency_flag": result.get("emergency_flag", False),
            "booking_status": result.get(
                "booking_status",
                "not_booked",
            ),
            "missing_fields": result.get("missing_fields", []),
        }

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "LangGraph execution failed. Session: %s",
            request.session_id,
        )

        raise HTTPException(
            status_code=500,
            detail="The appointment agent encountered an internal error.",
        )
