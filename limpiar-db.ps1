# Script para limpiar la base de datos ChromaDB
Write-Host "=== LIMPIEZA COMPLETA DE CHROMADB ===" -ForegroundColor Red

Write-Host "`n⚠️  ADVERTENCIA: Esto eliminará TODOS los documentos almacenados" -ForegroundColor Yellow
$confirm = Read-Host "¿Estás seguro? Escribe 'SI' para continuar"

if ($confirm -ne "SI") {
    Write-Host "Operación cancelada" -ForegroundColor Yellow
    exit
}

Write-Host "`n1. Deteniendo contenedores..." -ForegroundColor Yellow
try {
    Set-Location "c:\Programación\test2_hackathon2025\my-app"
    docker-compose down
    Write-Host "✅ Contenedores detenidos" -ForegroundColor Green
} catch {
    Write-Host "❌ Error deteniendo contenedores: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n2. Eliminando base de datos ChromaDB..." -ForegroundColor Yellow
try {
    # Eliminar la carpeta chroma_db del host
    $chromaPath = "c:\Programación\test2_hackathon2025\my-app\backend\chroma_db"
    if (Test-Path $chromaPath) {
        Remove-Item $chromaPath -Recurse -Force
        Write-Host "✅ Base de datos eliminada del host" -ForegroundColor Green
    } else {
        Write-Host "ℹ️  No se encontró carpeta chroma_db en el host" -ForegroundColor Cyan
    }
} catch {
    Write-Host "❌ Error eliminando base de datos: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n3. Reiniciando contenedores..." -ForegroundColor Yellow
try {
    docker-compose up -d
    Write-Host "✅ Contenedores reiniciados" -ForegroundColor Green
} catch {
    Write-Host "❌ Error reiniciando contenedores: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n4. Esperando a que el backend esté listo..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -Method Get
    Write-Host "✅ Backend funcionando" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Backend aún iniciando, espera unos segundos más" -ForegroundColor Yellow
}

Write-Host "`n🎉 Base de datos limpia!" -ForegroundColor Green
Write-Host "Ya puedes subir archivos nuevos sin documentos anteriores" -ForegroundColor Cyan
