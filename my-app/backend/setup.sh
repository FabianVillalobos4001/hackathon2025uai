#!/bin/bash

echo "🚀 Configurando el backend del sistema RAG..."

# Crear entorno virtual
echo "📦 Creando entorno virtual..."
python -m venv venv

# Activar entorno virtual
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Instalar dependencias
echo "📚 Instalando dependencias..."
pip install --upgrade pip
pip install -r requirements.txt

# Crear archivo .env si no existe
if [ ! -f .env ]; then
    echo "⚙️ Creando archivo de configuración..."
    cp .env.example .env
    echo "❗ IMPORTANTE: Edita el archivo .env y agrega tu API key de OpenAI"
fi

# Crear directorios necesarios
echo "📁 Creando directorios..."
mkdir -p uploads
mkdir -p chroma_db
mkdir -p logs

echo "✅ Configuración completada!"
echo ""
echo "📋 Próximos pasos:"
echo "1. Edita el archivo .env y agrega tu OPENAI_API_KEY"
echo "2. Ejecuta: python -m app.main"
echo "   o: uvicorn app.main:app --reload"
echo ""
echo "🌐 La API estará disponible en: http://localhost:8000"
echo "📖 Documentación automática en: http://localhost:8000/docs"
