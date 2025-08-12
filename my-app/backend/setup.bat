@echo off
echo 🚀 Configurando el backend del sistema RAG...

REM Crear entorno virtual
echo 📦 Creando entorno virtual...
python -m venv venv

REM Activar entorno virtual
echo 🔧 Activando entorno virtual...
call venv\Scripts\activate

REM Instalar dependencias
echo 📚 Instalando dependencias...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Crear archivo .env si no existe
if not exist .env (
    echo ⚙️ Creando archivo de configuración...
    copy .env.example .env
    echo ❗ IMPORTANTE: Edita el archivo .env y agrega tu API key de OpenAI
)

REM Crear directorios necesarios
echo 📁 Creando directorios...
if not exist uploads mkdir uploads
if not exist chroma_db mkdir chroma_db
if not exist logs mkdir logs

echo ✅ Configuración completada!
echo.
echo 📋 Próximos pasos:
echo 1. Edita el archivo .env y agrega tu OPENAI_API_KEY
echo 2. Ejecuta: python -m app.main
echo    o: uvicorn app.main:app --reload
echo.
echo 🌐 La API estará disponible en: http://localhost:8000
echo 📖 Documentación automática en: http://localhost:8000/docs

pause
