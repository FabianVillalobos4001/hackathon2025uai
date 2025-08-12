# Test PDF Upload con curl
Write-Host "=== Test de Subida PDF con curl ===" -ForegroundColor Green

# Crear archivo de texto con contenido de prueba (más simple)
$testContent = "Este es un documento de prueba para el sistema RAG.

Capítulo 1: Introducción
El procesamiento de documentos es fundamental para sistemas de recuperación de información.

Capítulo 2: Conceptos Básicos
- Vectorización de texto
- Bases de datos vectoriales
- Búsqueda semántica

Conclusión:
Este documento demuestra el funcionamiento del sistema RAG con archivos PDF."

$tempFile = Join-Path $env:TEMP "test-document.txt"
[System.IO.File]::WriteAllText($tempFile, $testContent, [System.Text.Encoding]::UTF8)

Write-Host "Archivo de prueba creado: $tempFile" -ForegroundColor Yellow

# Usar curl para la subida
try {
    Write-Host "Subiendo archivo con curl..." -ForegroundColor Yellow
    
    $curlCommand = @"
curl -X POST "http://localhost:8000/files/upload" \
  -F "file=@$tempFile" \
  -F "course_id=test-matematicas-pdf" \
  -F "section=pdf-testing"
"@
    
    Write-Host "Comando: $curlCommand" -ForegroundColor Gray
    
    # Ejecutar curl
    $result = & curl -X POST "http://localhost:8000/files/upload" -F "file=@$tempFile" -F "course_id=test-matematicas-pdf" -F "section=pdf-testing"
    
    Write-Host "✅ Respuesta del servidor:" -ForegroundColor Green
    Write-Host $result -ForegroundColor White
    
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
} finally {
    if (Test-Path $tempFile) {
        Remove-Item $tempFile -Force
        Write-Host "Archivo temporal eliminado" -ForegroundColor Gray
    }
}

# Verificar almacenamiento
Write-Host "`n=== Verificando almacenamiento ===" -ForegroundColor Green
try {
    $storageResult = & curl -X GET "http://localhost:8000/debug/course/test-matematicas-pdf"
    Write-Host $storageResult -ForegroundColor White
} catch {
    Write-Host "Error verificando almacenamiento: $($_.Exception.Message)" -ForegroundColor Red
}
