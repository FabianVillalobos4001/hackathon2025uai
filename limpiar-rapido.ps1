# Limpieza rápida de ChromaDB
Write-Host "=== LIMPIEZA RAPIDA ===" -ForegroundColor Yellow

Set-Location "c:\Programación\test2_hackathon2025\my-app"

Write-Host "Deteniendo servicios..." -ForegroundColor Yellow
docker-compose down

Write-Host "Eliminando carpeta chroma_db..." -ForegroundColor Yellow
$chromaPath = ".\backend\chroma_db"
if (Test-Path $chromaPath) {
    Remove-Item $chromaPath -Recurse -Force
    Write-Host "Eliminado" -ForegroundColor Green
}

Write-Host "Reiniciando servicios..." -ForegroundColor Yellow
docker-compose up -d

Write-Host "Esperando inicio..." -ForegroundColor Yellow
Start-Sleep -Seconds 8

Write-Host "✅ Listo! Base de datos limpia" -ForegroundColor Green
