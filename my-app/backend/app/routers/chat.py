# app/routers/chat.py
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any

from ..models.schemas import ChatRequest, ChatResponse, SearchRequest, SearchResult

router = APIRouter()

# Variable global para el servicio RAG
rag_service = None

def set_rag_service(service):
    global rag_service
    rag_service = service

@router.post("/message", response_model=dict)
async def send_message(request: ChatRequest):
    """Enviar un mensaje al agente y obtener respuesta"""
    try:
        if not rag_service:
            raise HTTPException(status_code=500, detail="Servicio RAG no inicializado")
        
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="El mensaje no puede estar vacío")
        
        # Convertir historial de conversación al formato esperado
        conversation_history = []
        for msg in request.conversation_history:
            conversation_history.append({
                "role": msg.role,
                "content": msg.content
            })
        
        # Generar respuesta usando RAG
        result = await rag_service.generate_response(
            course_id=request.course_id,
            user_message=request.message,
            conversation_history=conversation_history
        )
        
        return {
            "response": result["response"],
            "sources": result["sources"],
            "timestamp": result["timestamp"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generando respuesta: {str(e)}")

@router.post("/search", response_model=List[SearchResult])
async def search_content(request: SearchRequest):
    """Buscar contenido en los documentos de un curso"""
    try:
        if not rag_service:
            raise HTTPException(status_code=500, detail="Servicio RAG no inicializado")
        
        if not request.query.strip():
            raise HTTPException(status_code=400, detail="La consulta no puede estar vacía")
        
        # Realizar búsqueda
        results = await rag_service.search_relevant_content(
            course_id=request.course_id,
            query=request.query,
            limit=request.limit
        )
        
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error buscando contenido: {str(e)}")

@router.get("/health")
async def chat_health():
    """Verificar estado del servicio de chat"""
    return {
        "status": "healthy",
        "rag_service_available": rag_service is not None
    }
