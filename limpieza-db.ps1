# Script para limpiar la base de datos ChromaDB
Write-Host "=== LIMPIEZA DE BASE DE DATOS CHROMADB ===" -ForegroundColor Green

# Obtener la lista de cursos actual
Write-Host "`nCursos actuales en la base de datos:" -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/files/debug/all-courses" -Method Get
    $data = $response.Content | ConvertFrom-Json
    
    Write-Host "Total: $($data.total_courses) cursos" -ForegroundColor White
    
    foreach ($course in $data.courses) {
        Write-Host "- $($course.course_id): $($course.document_count) documentos" -ForegroundColor Gray
    }
    
} catch {
    Write-Host "Error obteniendo cursos: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`nRecomendacion:" -ForegroundColor Cyan
Write-Host "Los cursos con IDs extraños se crearon por errores en versiones anteriores." -ForegroundColor White
Write-Host "Puedes eliminar la carpeta chroma_db para empezar limpio o usar los endpoints de limpieza." -ForegroundColor White

Write-Host "`nPara reiniciar la base de datos limpia:" -ForegroundColor Yellow
Write-Host "1. docker-compose down" -ForegroundColor Gray
Write-Host "2. docker-compose exec backend rm -rf /app/chroma_db" -ForegroundColor Gray
Write-Host "3. docker-compose up -d" -ForegroundColor Gray

Write-Host "`nAhora puedes probar subir el PDF de Optimizacion de nuevo!" -ForegroundColor Green
