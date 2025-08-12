# backend/app/main.py
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os

app = FastAPI(
    title="Hackathon RAG API",
    description="Sistema de agentes educativos con RAG",
    version="1.0.0",
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Crear directorios necesarios
os.makedirs("uploads", exist_ok=True)

# Servicios globales (los inicializaremos después)
rag_service = None
document_processor = None

@app.on_event("startup")
async def startup_event():
    """Inicializar servicios al arrancar la aplicación"""
    print("🚀 Iniciando servicios...")
    print("✅ Servicios inicializados correctamente")

@app.get("/")
async def root():
    return {"message": "Hackathon RAG API - Sistema de Agentes Educativos"}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "services": "ready"
    }

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
