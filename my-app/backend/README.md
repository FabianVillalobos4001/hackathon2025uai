# Backend - Sistema RAG Educativo

Sistema de backend con RAG (Retrieval Augmented Generation) para agentes educativos usando FastAPI, OpenAI y ChromaDB.

## 🚀 Características

- **RAG (Retrieval Augmented Generation)** con ChromaDB
- **Procesamiento de documentos** (PDF, DOCX, PPTX, TXT)
- **API REST** con FastAPI
- **Búsqueda semántica** por curso
- **Respuestas contextualizadas** con OpenAI GPT-4
- **Gestión de archivos** por curso y sección

## 📋 Prerrequisitos

- Python 3.8 o superior
- API Key de OpenAI
- Git (opcional)

## ⚙️ Instalación

### Windows
```bash
cd backend
setup.bat
```

### Linux/Mac
```bash
cd backend
chmod +x setup.sh
./setup.sh
```

### Manual
```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Configurar variables de entorno
cp .env.example .env
# Editar .env y agregar tu OPENAI_API_KEY
```

## 🔧 Configuración

1. Copia `.env.example` a `.env`
2. Edita `.env` y configura:
   ```
   OPENAI_API_KEY=tu_api_key_de_openai_aqui
   ```

## 🏃‍♂️ Ejecución

```bash
# Activar entorno virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Ejecutar servidor
python -m app.main
# o
uvicorn app.main:app --reload
```

La API estará disponible en: http://localhost:8000
Documentación automática en: http://localhost:8000/docs

## 📚 API Endpoints

### Chat
- `POST /api/chat/message` - Enviar mensaje al agente
- `POST /api/chat/search` - Buscar contenido en documentos
- `GET /api/chat/health` - Estado del servicio de chat

### Archivos
- `POST /api/files/upload` - Subir archivo
- `DELETE /api/files/delete/{course_id}/{document_id}` - Eliminar archivo
- `GET /api/files/supported-types` - Tipos de archivo soportados

### Cursos
- `DELETE /api/courses/delete/{course_id}` - Eliminar curso
- `GET /api/courses/stats/{course_id}` - Estadísticas del curso

### Sistema
- `GET /` - Información básica
- `GET /health` - Estado del sistema

## 📖 Ejemplos de uso

### Subir un archivo
```python
import requests

files = {'file': open('documento.pdf', 'rb')}
data = {
    'course_id': 'curso_123',
    'section': 'apuntes'
}

response = requests.post(
    'http://localhost:8000/api/files/upload',
    files=files,
    data=data
)
```

### Enviar mensaje al agente
```python
import requests

data = {
    "message": "¿Cuáles son los conceptos principales de estructuras de datos?",
    "course_id": "curso_123",
    "conversation_history": []
}

response = requests.post(
    'http://localhost:8000/api/chat/message',
    json=data
)
```

## 📁 Estructura del proyecto

```
backend/
├── app/
│   ├── core/
│   │   ├── config.py          # Configuración
│   │   └── database.py        # Base de datos
│   ├── models/
│   │   └── schemas.py         # Modelos Pydantic
│   ├── routers/
│   │   ├── chat.py           # Endpoints de chat
│   │   ├── files.py          # Endpoints de archivos
│   │   └── courses.py        # Endpoints de cursos
│   ├── services/
│   │   ├── rag_service.py    # Servicio RAG principal
│   │   └── document_processor.py  # Procesador de documentos
│   └── main.py               # Aplicación principal
├── uploads/                  # Archivos subidos
├── chroma_db/               # Base de datos vectorial
├── requirements.txt         # Dependencias
├── .env.example            # Configuración de ejemplo
└── README.md               # Este archivo
```

## 🔍 Tipos de archivo soportados

- **PDF** (.pdf)
- **Word** (.docx)
- **PowerPoint** (.pptx)
- **Texto plano** (.txt)

## 🛠️ Tecnologías utilizadas

- **FastAPI** - Framework web
- **OpenAI** - Generación de respuestas y embeddings
- **ChromaDB** - Base de datos vectorial
- **LangChain** - Procesamiento de texto y embeddings
- **PyPDF2** - Procesamiento de PDFs
- **python-docx** - Procesamiento de documentos Word
- **python-pptx** - Procesamiento de presentaciones

## 🚨 Solución de problemas

### Error: "Import ... could not be resolved"
Asegúrate de que el entorno virtual esté activado y las dependencias instaladas:
```bash
pip install -r requirements.txt
```

### Error: "OPENAI_API_KEY not found"
Verifica que el archivo `.env` existe y contiene tu API key:
```
OPENAI_API_KEY=tu_api_key_aqui
```

### Error de permisos en archivos
En Windows, ejecuta como administrador o verifica los permisos de la carpeta.

## 📝 Logs

Los logs del sistema se guardan en la carpeta `logs/` y se muestran en la consola durante la ejecución.

## 🤝 Contribución

1. Haz fork del proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request
