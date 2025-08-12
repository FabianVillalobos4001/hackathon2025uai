# backend/app/main.py
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os

from .routers import chat, files, courses
from .services.rag_service import RAGService
from .services.document_processor import DocumentProcessor

app = FastAPI(
    title="Hackathon RAG API",
    description="Sistema de agentes educativos con RAG",
    version="1.0.0",
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Crear directorios necesarios
os.makedirs("uploads", exist_ok=True)
os.makedirs("chroma_db", exist_ok=True)

# Servicios globales
rag_service = None
document_processor = None

# Incluir routers
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(files.router, prefix="/api/files", tags=["files"])
app.include_router(courses.router, prefix="/api/courses", tags=["courses"])

@app.on_event("startup")
async def startup_event():
    """Inicializar servicios al arrancar la aplicación"""
    global rag_service, document_processor
    
    print("🚀 Iniciando servicios...")
    
    try:
        # Inicializar procesador de documentos
        document_processor = DocumentProcessor()
        
        # Inicializar servicio RAG
        rag_service = RAGService()
        await rag_service.initialize()
        
        # Configurar servicios en los routers
        chat.set_rag_service(rag_service)
        files.set_rag_service(rag_service)
        courses.set_rag_service(rag_service)
        
        print("✅ Servicios inicializados correctamente")
        
    except Exception as e:
        print(f"❌ Error inicializando servicios: {e}")
        raise e

@app.on_event("shutdown")
async def shutdown_event():
    """Limpiar recursos al cerrar la aplicación"""
    print("🔄 Cerrando servicios...")

@app.get("/")
async def root():
    return {"message": "Hackathon RAG API - Sistema de Agentes Educativos"}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "rag_service": rag_service is not None,
        "document_processor": document_processor is not None
    }

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
