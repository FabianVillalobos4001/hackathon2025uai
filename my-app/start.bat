@echo off
REM Script para iniciar la aplicación con Docker en Windows

echo 🚀 Iniciando Hackathon RAG App con Docker...

REM Verificar si Docker está instalado
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker no está instalado. Por favor instala Docker primero.
    pause
    exit /b 1
)

REM Verificar si Docker Compose está instalado
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker Compose no está instalado. Por favor instala Docker Compose primero.
    pause
    exit /b 1
)

REM Verificar si el archivo .env existe
if not exist .env (
    echo ⚠️  Archivo .env no encontrado. Creando uno desde backend\.env.example...
    copy backend\.env.example .env
    echo 📝 Por favor edita el archivo .env con tu API key de OpenAI
)

REM Construir e iniciar los contenedores
echo 🔨 Construyendo contenedores Docker...
docker-compose build

echo 🏁 Iniciando servicios...
docker-compose up -d

echo.
echo ✅ Aplicación iniciada correctamente!
echo.
echo 📱 Frontend: http://localhost:5173
echo 🔧 Backend API: http://localhost:8000
echo 📚 Documentación API: http://localhost:8000/docs
echo.
echo Para ver logs en tiempo real:
echo   docker-compose logs -f
echo.
echo Para detener la aplicación:
echo   docker-compose down
echo.
pause
