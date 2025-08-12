# Script para diagnosticar archivos en RAG
Write-Host "=== DIAGNOSTICO DE ARCHIVOS EN RAG ===" -ForegroundColor Green

# 1. Verificar rutas correctas de debug
Write-Host "`n1. Verificando debug endpoints con rutas correctas..." -ForegroundColor Yellow

try {
    # Ruta correcta con prefijo /api/files
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/files/debug/all-courses" -Method Get
    $data = $response.Content | ConvertFrom-Json
    
    Write-Host "✅ Total de cursos: $($data.total_courses)" -ForegroundColor Green
    
    if ($data.courses.Count -gt 0) {
        Write-Host "`n📚 Cursos encontrados:" -ForegroundColor Cyan
        foreach ($course in $data.courses) {
            Write-Host "  - Curso: $($course.course_id)" -ForegroundColor White
            Write-Host "    Documentos: $($course.document_count)" -ForegroundColor Gray
        }
    } else {
        Write-Host "❌ No se encontraron cursos en la base de datos" -ForegroundColor Red
    }
    
} catch {
    Write-Host "❌ Error accediendo a debug: $($_.Exception.Message)" -ForegroundColor Red
}

# 2. Verificar curso específico "Optimización"
Write-Host "`n2. Verificando curso 'Optimización'..." -ForegroundColor Yellow

try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/files/debug/course/Optimización" -Method Get
    $data = $response.Content | ConvertFrom-Json
    
    Write-Host "✅ Curso encontrado: $($data.course_id)" -ForegroundColor Green
    Write-Host "📄 Documentos: $($data.document_count)" -ForegroundColor White
    
    if ($data.document_ids.Count -gt 0) {
        Write-Host "`n📋 IDs de documentos:" -ForegroundColor Cyan
        foreach ($id in $data.document_ids) {
            Write-Host "  - $id" -ForegroundColor Gray
        }
    }
    
} catch {
    Write-Host "❌ Curso 'Optimización' no encontrado o error: $($_.Exception.Message)" -ForegroundColor Red
    
    # Intentar con otros posibles nombres
    $courseNames = @("optimizacion", "Optimizacion", "optimización")
    
    foreach ($courseName in $courseNames) {
        Write-Host "Intentando con '$courseName'..." -ForegroundColor Yellow
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:8000/api/files/debug/course/$courseName" -Method Get
            $data = $response.Content | ConvertFrom-Json
            Write-Host "✅ Encontrado como '$courseName' con $($data.document_count) documentos" -ForegroundColor Green
            break
        } catch {
            Write-Host "❌ No encontrado como '$courseName'" -ForegroundColor Red
        }
    }
}

# 3. Información de almacenamiento
Write-Host "`n3. Información de almacenamiento..." -ForegroundColor Yellow

try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/files/debug/storage-info" -Method Get
    $data = $response.Content | ConvertFrom-Json
    
    Write-Host "✅ ChromaDB Status: $($data.status)" -ForegroundColor Green
    Write-Host "📊 Total Collections: $($data.collections_count)" -ForegroundColor White
    
    if ($data.collections.Count -gt 0) {
        Write-Host "`n🗂️ Collections:" -ForegroundColor Cyan
        foreach ($collection in $data.collections) {
            Write-Host "  - $collection" -ForegroundColor Gray
        }
    }
    
} catch {
    Write-Host "❌ Error obteniendo info de almacenamiento: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n=== DIAGNOSTICO COMPLETO ===" -ForegroundColor Green
