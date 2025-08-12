# 🎓 Hackathon RAG - Sistema Educativo con IA

Sistema completo de asistente educativo con agentes de IA y RAG (Retrieval Augmented Generation) para gestión de cursos y documentos académicos.

## 🏗️ Arquitectura

- **Frontend**: React + TypeScript + Tailwind CSS + Vite
- **Backend**: FastAPI + Python + OpenAI + ChromaDB
- **Contenedores**: Docker + Docker Compose

## 🚀 Inicio Rápido con Docker

### Prerrequisitos

1. **Docker Desktop** instalado y ejecutándose
2. **API Key de OpenAI** (obtener en https://platform.openai.com/api-keys)

### Instalación y Ejecución

1. **Clonar y navegar al proyecto**:
   ```bash
   cd my-app
   ```

2. **Configurar variables de entorno**:
   ```bash
   # Copiar el archivo de ejemplo
   copy backend\.env.example .env
   
   # Editar .env y agregar tu API key de OpenAI
   OPENAI_API_KEY=tu_api_key_aqui
   ```

3. **Iniciar con Docker** (Windows):
   ```bash
   start.bat
   ```
   
   O manualmente:
   ```bash
   docker-compose build
   docker-compose up -d
   ```

### 🌐 URLs de la Aplicación

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **Documentación API**: http://localhost:8000/docs
- **API Alternativa**: http://localhost:8000/redoc

## 📱 Funcionalidades

### 🎯 Frontend (React)
- ✅ **Gestión de Cursos**: Crear, visualizar y eliminar cursos
- ✅ **Biblioteca de Documentos**: Organización por cursos y categorías
- ✅ **Interfaz de Chat**: Comunicación con agentes de IA
- ✅ **Carga de Archivos**: Soporte para PDF, DOCX, PPTX, TXT
- ✅ **Navegación Intuitiva**: Router con sidebar y páginas organizadas

### 🤖 Backend (FastAPI)
- ✅ **API RESTful**: Endpoints completos para cursos, archivos y chat
- ✅ **Procesamiento de Documentos**: Extracción de texto de múltiples formatos
- ✅ **Sistema RAG**: Búsqueda semántica con ChromaDB
- ✅ **Agentes de IA**: Integración con OpenAI GPT-4
- ✅ **Gestión de Archivos**: Upload, almacenamiento y procesamiento
- ✅ **CORS Configurado**: Comunicación segura frontend-backend

## 🗂️ Estructura del Proyecto

```
my-app/
├── frontend/                 # Aplicación React
│   ├── src/
│   │   ├── components/      # Componentes reutilizables
│   │   ├── pages/          # Páginas principales
│   │   ├── lib/            # Utilidades y API
│   │   └── types.ts        # Tipos TypeScript
│   ├── Dockerfile
│   └── package.json
│
├── backend/                 # API FastAPI
│   ├── app/
│   │   ├── routers/        # Endpoints de la API
│   │   ├── services/       # Lógica de negocio
│   │   ├── models/         # Modelos de datos
│   │   └── main.py         # Punto de entrada
│   ├── uploads/            # Archivos subidos
│   ├── chroma_db/          # Base de datos vectorial
│   ├── Dockerfile
│   └── requirements.txt
│
├── docker-compose.yml       # Configuración de servicios
├── .env                    # Variables de entorno
├── start.bat              # Script de inicio (Windows)
└── start.sh               # Script de inicio (Linux/Mac)
```

## 🔧 Comandos Útiles de Docker

```bash
# Ver logs en tiempo real
docker-compose logs -f

# Ver logs solo del backend
docker-compose logs -f backend

# Ver logs solo del frontend
docker-compose logs -f frontend

# Reconstruir contenedores
docker-compose build --no-cache

# Detener servicios
docker-compose down

# Limpiar volúmenes y reiniciar
docker-compose down -v
docker-compose up --build

# Acceder al contenedor del backend
docker-compose exec backend bash

# Ver estado de contenedores
docker-compose ps
```

## 🔑 Configuración de Variables de Entorno

### Archivo `.env` (raíz del proyecto):
```env
# API Key de OpenAI (OBLIGATORIO)
OPENAI_API_KEY=tu_api_key_aqui

# URLs de servicios
VITE_API_URL=http://localhost:8000
FRONTEND_URL=http://localhost:5173

# Configuración del backend
CHROMA_DB_PATH=./chroma_db
HOST=0.0.0.0
PORT=8000
```

## 🐛 Solución de Problemas

### Docker Desktop no está ejecutándose
```bash
# Iniciar Docker Desktop manualmente
start "C:\Program Files\Docker\Docker\Docker Desktop.exe"

# Esperar unos minutos y volver a intentar
docker-compose up
```

### Error de puertos ocupados
```bash
# Verificar qué está usando el puerto
netstat -ano | findstr :8000
netstat -ano | findstr :5173

# Cambiar puertos en docker-compose.yml si es necesario
```

### Problemas de permisos en archivos
```bash
# Limpiar y reconstruir
docker-compose down -v
docker system prune -f
docker-compose build --no-cache
docker-compose up
```

## 📚 API Endpoints

### Cursos
- `GET /api/courses/` - Listar cursos
- `POST /api/courses/` - Crear curso
- `DELETE /api/courses/{course_id}` - Eliminar curso

### Archivos
- `POST /api/files/upload/{course_id}` - Subir archivo
- `GET /api/files/{course_id}` - Listar archivos del curso
- `DELETE /api/files/{file_id}` - Eliminar archivo

### Chat
- `POST /api/chat/` - Enviar mensaje al agente IA
- `GET /api/chat/history/{course_id}` - Historial de conversación

## 🤝 Desarrollo

### Modo de desarrollo local (sin Docker)

**Backend**:
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend**:
```bash
cd frontend
npm install
npm run dev
```

## 📄 Licencia

Este proyecto está bajo la licencia MIT.
