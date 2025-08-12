#!/bin/bash

# Script para iniciar la aplicación con Docker

echo "🚀 Iniciando Hackathon RAG App con Docker..."

# Verificar si Docker está instalado
if ! command -v docker &> /dev/null; then
    echo "❌ Docker no está instalado. Por favor instala Docker primero."
    exit 1
fi

# Verificar si Docker Compose está instalado
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose no está instalado. Por favor instala Docker Compose primero."
    exit 1
fi

# Verificar si el archivo .env existe
if [ ! -f .env ]; then
    echo "⚠️  Archivo .env no encontrado. Creando uno desde .env.example..."
    cp backend/.env.example .env
    echo "📝 Por favor edita el archivo .env con tu API key de OpenAI"
fi

# Construir e iniciar los contenedores
echo "🔨 Construyendo contenedores Docker..."
docker-compose build

echo "🏁 Iniciando servicios..."
docker-compose up -d

echo ""
echo "✅ Aplicación iniciada correctamente!"
echo ""
echo "📱 Frontend: http://localhost:5173"
echo "🔧 Backend API: http://localhost:8000"
echo "📚 Documentación API: http://localhost:8000/docs"
echo ""
echo "Para ver logs en tiempo real:"
echo "  docker-compose logs -f"
echo ""
echo "Para detener la aplicación:"
echo "  docker-compose down"
