# Test de subida de archivo con ruta corregida
Write-Host "=== TEST DE SUBIDA CON RUTA CORREGIDA ===" -ForegroundColor Green

# Crear archivo de prueba
$testContent = "Este es un documento de prueba para verificar la subida de archivos al sistema RAG de Optimización (con tilde)."
$tempFile = Join-Path $env:TEMP "test-optimizacion.txt"
[System.IO.File]::WriteAllText($tempFile, $testContent, [System.Text.Encoding]::UTF8)

Write-Host "`nArchivo de prueba creado: $tempFile" -ForegroundColor Yellow

# Test con la ruta corregida /api/files/upload
try {
    Write-Host "`nProbando subida con ruta corregida..." -ForegroundColor Yellow
    
    # Usar Invoke-RestMethod con multipart/form-data
    $boundary = [System.Guid]::NewGuid().ToString()
    $LF = "`r`n"
    
    $fileContent = [System.IO.File]::ReadAllText($tempFile)
    
    $bodyLines = @(
        "--$boundary",
        "Content-Disposition: form-data; name=`"course_id`"$LF",
        "Optimización",
        "--$boundary",
        "Content-Disposition: form-data; name=`"section`"$LF", 
        "syllabus",
        "--$boundary",
        "Content-Disposition: form-data; name=`"file`"; filename=`"test-optimizacion.txt`"",
        "Content-Type: text/plain$LF",
        $fileContent,
        "--$boundary--$LF"
    )
    
    $body = $bodyLines -join $LF
    
    $response = Invoke-RestMethod -Uri "http://localhost:8000/api/files/upload" -Method Post -Body $body -ContentType "multipart/form-data; boundary=$boundary"
    
    Write-Host "✅ Archivo subido exitosamente!" -ForegroundColor Green
    Write-Host "  - Document ID: $($response.document_id)" -ForegroundColor White
    Write-Host "  - Chunks: $($response.chunks_count)" -ForegroundColor White
    Write-Host "  - Status: $($response.status)" -ForegroundColor White
    
    # Verificar que se almacenó
    Write-Host "`nVerificando almacenamiento..." -ForegroundColor Yellow
    $storageResponse = Invoke-WebRequest -Uri "http://localhost:8000/api/files/debug/course/Optimización" -Method Get
    $storageData = $storageResponse.Content | ConvertFrom-Json
    
    Write-Host "✅ Curso: $($storageData.course_id)" -ForegroundColor Green
    Write-Host "  - Documentos: $($storageData.document_count)" -ForegroundColor White
    
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.ErrorDetails) {
        Write-Host "Detalles: $($_.ErrorDetails.Message)" -ForegroundColor Red
    }
} finally {
    if (Test-Path $tempFile) {
        Remove-Item $tempFile -Force
        Write-Host "`nArchivo temporal eliminado" -ForegroundColor Gray
    }
}

Write-Host "`n🎉 Ahora puedes probar en el frontend!" -ForegroundColor Green
Write-Host "Ve a http://localhost:5173 y sube tu PDF de Optimización" -ForegroundColor Cyan
