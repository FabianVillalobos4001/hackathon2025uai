# app/routers/courses.py
from fastapi import APIRouter, HTTPException
from typing import List

router = APIRouter()

# Variable global para el servicio RAG
rag_service = None

def set_rag_service(service):
    global rag_service
    rag_service = service

@router.delete("/delete/{course_id}")
async def delete_course(course_id: str):
    """Eliminar un curso completo del sistema"""
    try:
        if not rag_service:
            raise HTTPException(status_code=500, detail="Servicio RAG no inicializado")
        
        # Eliminar del índice RAG
        await rag_service.delete_course(course_id)
        
        return {"message": f"Curso {course_id} eliminado correctamente"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error eliminando curso: {str(e)}")

@router.get("/stats/{course_id}")
async def get_course_stats(course_id: str):
    """Obtener estadísticas de un curso"""
    try:
        if not rag_service:
            raise HTTPException(status_code=500, detail="Servicio RAG no inicializado")
        
        # TODO: Implementar estadísticas del curso
        # Por ahora retornamos datos básicos
        
        return {
            "course_id": course_id,
            "documents_indexed": "N/A",  # Implementar conteo real
            "chunks_total": "N/A",      # Implementar conteo real
            "last_updated": "N/A"       # Implementar fecha real
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error obteniendo estadísticas: {str(e)}")
