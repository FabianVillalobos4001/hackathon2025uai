# app/routers/files.py
from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
import aiofiles
import os
import uuid
from datetime import datetime
from typing import Optional

from ..models.schemas import FileMetadata

router = APIRouter()

# Variable global para el servicio RAG (se inicializará en main.py)
rag_service = None

def set_rag_service(service):
    global rag_service
    rag_service = service

@router.post("/upload", response_model=dict)
async def upload_file(
    file: UploadFile = File(...),
    course_id: str = Form(...),
    section: str = Form(...)
):
    """Subir y procesar un archivo"""
    try:
        if not rag_service:
            raise HTTPException(status_code=500, detail="Servicio RAG no inicializado")
        
        # Validar archivo
        if not file.filename:
            raise HTTPException(status_code=400, detail="No se proporcionó un archivo")
        
        # Generar ID único para el archivo
        file_id = str(uuid.uuid4())
        file_extension = file.filename.split('.')[-1] if '.' in file.filename else ''
        filename = f"{file_id}.{file_extension}"
        
        # Guardar archivo
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, filename)
        
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # Crear metadata del archivo
        file_metadata = {
            "id": file_id,
            "original_name": file.filename,
            "filename": filename,
            "mimetype": file.content_type or "application/octet-stream",
            "size": len(content),
            "section": section,
            "course_id": course_id,
            "uploaded_at": datetime.now().isoformat()  # Convertir datetime a string
        }
        
        # Procesar con RAG
        try:
            result = await rag_service.add_document(course_id, file_path, file_metadata)
            
            return {
                "message": "Archivo subido y procesado correctamente",
                "file": file_metadata,
                "processing_result": result
            }
            
        except Exception as e:
            # Si falla el procesamiento RAG, eliminar el archivo
            if os.path.exists(file_path):
                os.remove(file_path)
            raise HTTPException(status_code=500, detail=f"Error procesando archivo: {str(e)}")
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno del servidor: {str(e)}")

@router.delete("/delete/{course_id}/{document_id}")
async def delete_file(course_id: str, document_id: str):
    """Eliminar un archivo del sistema"""
    try:
        if not rag_service:
            raise HTTPException(status_code=500, detail="Servicio RAG no inicializado")
        
        # Eliminar del índice RAG
        await rag_service.delete_document(course_id, document_id)
        
        # TODO: Eliminar archivo físico si es necesario
        # Necesitarías mantener un registro de qué archivo corresponde a qué document_id
        
        return {"message": "Archivo eliminado correctamente"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error eliminando archivo: {str(e)}")

@router.get("/supported-types")
async def get_supported_types():
    """Obtener tipos de archivo soportados"""
    return {
        "supported_types": [
            "application/pdf",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/vnd.openxmlformats-officedocument.presentationml.presentation",
            "text/plain"
        ],
        "descriptions": {
            "application/pdf": "Archivos PDF",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "Documentos Word (.docx)",
            "application/vnd.openxmlformats-officedocument.presentationml.presentation": "Presentaciones PowerPoint (.pptx)",
            "text/plain": "Archivos de texto plano (.txt)"
        }
    }

@router.get("/debug/course/{course_id}")
async def debug_course_documents(course_id: str):
    """Debug: Listar documentos en un curso específico"""
    try:
        if not rag_service:
            raise HTTPException(status_code=500, detail="Servicio RAG no inicializado")
        
        # Obtener información de los documentos en ChromaDB
        collection = await rag_service.get_or_create_collection(course_id)
        
        # Obtener todos los documentos de la colección
        results = collection.get()
        
        return {
            "course_id": course_id,
            "total_documents": len(results["ids"]) if results["ids"] else 0,
            "document_ids": results["ids"],
            "metadatas": results["metadatas"],
            "collection_name": f"course_{course_id}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error obteniendo información del curso: {str(e)}")

@router.get("/debug/all-courses")
async def debug_all_courses():
    """Debug: Listar todas las colecciones (cursos) en ChromaDB"""
    try:
        if not rag_service:
            raise HTTPException(status_code=500, detail="Servicio RAG no inicializado")
        
        # Listar todas las colecciones
        collections = rag_service.client.list_collections()
        
        course_info = []
        for collection in collections:
            results = collection.get()
            course_info.append({
                "collection_name": collection.name,
                "course_id": collection.name.replace("course_", ""),
                "document_count": len(results["ids"]) if results["ids"] else 0,
                "document_ids": results["ids"] if results["ids"] else []
            })
        
        return {
            "total_courses": len(collections),
            "courses": course_info
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listando cursos: {str(e)}")

@router.get("/debug/storage-info")
async def debug_storage_info():
    """Debug: Información del almacenamiento"""
    try:
        upload_dir = "uploads"
        chroma_dir = "chroma_db"
        
        # Contar archivos en uploads
        uploaded_files = []
        if os.path.exists(upload_dir):
            for filename in os.listdir(upload_dir):
                file_path = os.path.join(upload_dir, filename)
                if os.path.isfile(file_path):
                    uploaded_files.append({
                        "filename": filename,
                        "size": os.path.getsize(file_path),
                        "path": file_path
                    })
        
        # Información de ChromaDB
        chroma_info = {
            "exists": os.path.exists(chroma_dir),
            "files": []
        }
        if os.path.exists(chroma_dir):
            for filename in os.listdir(chroma_dir):
                file_path = os.path.join(chroma_dir, filename)
                if os.path.isfile(file_path):
                    chroma_info["files"].append({
                        "filename": filename,
                        "size": os.path.getsize(file_path)
                    })
        
        return {
            "uploads": {
                "directory": upload_dir,
                "exists": os.path.exists(upload_dir),
                "file_count": len(uploaded_files),
                "files": uploaded_files
            },
            "chroma_db": chroma_info,
            "rag_service_status": rag_service is not None
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error obteniendo información de almacenamiento: {str(e)}")
