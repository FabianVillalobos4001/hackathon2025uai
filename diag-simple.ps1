# Diagnostico simple de archivos RAG
Write-Host "=== DIAGNOSTICO RAG ===" -ForegroundColor Green

# Verificar cursos
Write-Host "`nVerificando cursos..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/files/debug/all-courses" -Method Get
    $data = $response.Content | ConvertFrom-Json
    
    Write-Host "Total cursos: $($data.total_courses)" -ForegroundColor Green
    
    foreach ($course in $data.courses) {
        Write-Host "- $($course.course_id): $($course.document_count) docs" -ForegroundColor White
    }
    
} catch {
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
}

# Verificar storage
Write-Host "`nVerificando almacenamiento..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/files/debug/storage-info" -Method Get
    $data = $response.Content | ConvertFrom-Json
    
    Write-Host "ChromaDB: $($data.status)" -ForegroundColor Green
    Write-Host "Collections: $($data.collections_count)" -ForegroundColor White
    
    foreach ($collection in $data.collections) {
        Write-Host "- $collection" -ForegroundColor Gray
    }
    
} catch {
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`nDiagnostico completo" -ForegroundColor Green
