"""
KrishiMitra AI - Chat API Routes
AI chat with multi-agent orchestration, session management
"""
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Body
from loguru import logger
from app.core.security import get_current_user_id
from app.agents.orchestrator import orchestrator
from app.db.mongodb import get_collection, Collections
from app.models.schemas import ChatRequest, ChatResponse, Language
from bson import ObjectId

router = APIRouter()


@router.post("/", response_model=ChatResponse, summary="Send a message to KrishiMitra AI")
async def chat(
    request: ChatRequest,
    farmer_id: str = Depends(get_current_user_id),
):
    """
    Main chat endpoint for all farmer queries.

    The system will:
    1. Classify the intent using Intent Routing Agent
    2. Route to the appropriate specialist agent (Crop/Disease/Weather/etc.)
    3. Perform RAG retrieval from farming knowledge base
    4. Generate response using IBM Granite 4.0
    5. Store conversation history in MongoDB

    **Supported intents**: crop_recommendation, disease_diagnosis, weather_query,
    soil_analysis, fertilizer_advice, pest_control, irrigation_plan,
    government_schemes, market_prices, sustainability
    """
    # Get farmer profile for context
    farmer_col = get_collection(Collections.FARMERS)
    farmer = await farmer_col.find_one({"_id": ObjectId(farmer_id)})

    if not farmer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farmer not found")

    # Get or create session
    session_id = request.session_id or str(uuid.uuid4())

    # Get chat history for context
    history = []
    if request.include_history:
        chat_col = get_collection(Collections.CHAT_HISTORY)
        recent_messages = await chat_col.find(
            {"farmer_id": farmer_id, "session_id": session_id},
            sort=[("timestamp", -1)],
            limit=10,
        ).to_list(10)
        history = list(reversed(recent_messages))

    # Process through agent orchestrator
    try:
        result = await orchestrator.process_query(
            query=request.message,
            farmer_profile=farmer,
            context=request.context,
            language=request.language.value,
            multi_agent=False,
        )
    except Exception as e:
        logger.error(f"Agent processing error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI processing error: {str(e)}"
        )

    # Store conversation
    chat_col = get_collection(Collections.CHAT_HISTORY)
    await chat_col.insert_many([
        {
            "farmer_id": farmer_id,
            "session_id": session_id,
            "role": "user",
            "content": request.message,
            "timestamp": datetime.utcnow(),
        },
        {
            "farmer_id": farmer_id,
            "session_id": session_id,
            "role": "assistant",
            "content": result.get("response", ""),
            "agent_used": result.get("agent_name"),
            "sources": result.get("sources", []),
            "timestamp": datetime.utcnow(),
        }
    ])

    return ChatResponse(
        session_id=session_id,
        message=result.get("response", "I'm sorry, I couldn't process that. Please try again."),
        agent_used=result.get("agent_name", "general"),
        sources=result.get("sources", []),
        confidence=result.get("confidence", 0.0),
        language=request.language,
        follow_up_questions=result.get("follow_up_questions", []),
        processing_time_ms=result.get("total_processing_ms", 0),
    )


@router.post("/multi-agent", response_model=ChatResponse,
             summary="Multi-agent parallel processing for complex queries")
async def multi_agent_chat(
    request: ChatRequest,
    farmer_id: str = Depends(get_current_user_id),
):
    """
    Advanced multi-agent mode. Runs multiple specialist agents in parallel
    and uses the Decision Fusion Agent to synthesize a comprehensive response.
    Best for complex, multi-faceted farming questions.
    """
    farmer_col = get_collection(Collections.FARMERS)
    farmer = await farmer_col.find_one({"_id": ObjectId(farmer_id)})

    session_id = request.session_id or str(uuid.uuid4())

    result = await orchestrator.process_query(
        query=request.message,
        farmer_profile=farmer,
        context=request.context,
        language=request.language.value,
        multi_agent=True,
    )

    # Use fused response if available
    message = result.get("fused_response") or result.get("response", "")

    return ChatResponse(
        session_id=session_id,
        message=message,
        agent_used="decision_fusion",
        sources=result.get("sources", []),
        confidence=result.get("confidence", 0.0),
        language=request.language,
        follow_up_questions=result.get("follow_up_questions", []),
        processing_time_ms=result.get("total_processing_ms", 0),
    )


@router.get("/history/{session_id}", summary="Get chat history for a session")
async def get_chat_history(
    session_id: str,
    farmer_id: str = Depends(get_current_user_id),
    limit: int = 50,
):
    """Retrieve conversation history for a session."""
    chat_col = get_collection(Collections.CHAT_HISTORY)
    messages = await chat_col.find(
        {"farmer_id": farmer_id, "session_id": session_id},
        sort=[("timestamp", 1)],
    ).limit(limit).to_list(limit)

    return {
        "session_id": session_id,
        "messages": [
            {
                "role": m["role"],
                "content": m["content"],
                "timestamp": m["timestamp"].isoformat(),
                "agent_used": m.get("agent_used"),
                "sources": m.get("sources", []),
            }
            for m in messages
        ],
        "total": len(messages),
    }


@router.get("/sessions", summary="List all chat sessions")
async def list_sessions(farmer_id: str = Depends(get_current_user_id)):
    """List all conversation sessions for the current farmer."""
    chat_col = get_collection(Collections.CHAT_HISTORY)
    pipeline = [
        {"$match": {"farmer_id": farmer_id}},
        {"$group": {
            "_id": "$session_id",
            "last_message": {"$last": "$content"},
            "last_time": {"$last": "$timestamp"},
            "message_count": {"$sum": 1},
        }},
        {"$sort": {"last_time": -1}},
        {"$limit": 20},
    ]
    sessions = await chat_col.aggregate(pipeline).to_list(20)
    return {"sessions": [
        {"session_id": s["_id"], "last_message": s["last_message"][:80],
         "last_time": s["last_time"].isoformat(), "message_count": s["message_count"]}
        for s in sessions
    ]}


@router.delete("/sessions/{session_id}", summary="Delete a chat session")
async def delete_session(
    session_id: str,
    farmer_id: str = Depends(get_current_user_id),
):
    """Delete all messages in a session."""
    chat_col = get_collection(Collections.CHAT_HISTORY)
    result = await chat_col.delete_many({"farmer_id": farmer_id, "session_id": session_id})
    return {"deleted_count": result.deleted_count}
