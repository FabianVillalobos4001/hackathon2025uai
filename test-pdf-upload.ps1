# Test PDF Upload Script
# Este script prueba la subida de un archivo PDF al sistema RAG

Write-Host "=== Test de Subida de Archivo PDF ===" -ForegroundColor Green

# Crear un archivo PDF de prueba simple (simulado como texto)
$testPdfContent = @"
%PDF-1.4
1 0 obj
<<
/Type /Catalog
/Pages 2 0 R
>>
endobj

2 0 obj
<<
/Type /Pages
/Kids [3 0 R]
/Count 1
>>
endobj

3 0 obj
<<
/Type /Page
/Parent 2 0 R
/MediaBox [0 0 612 792]
/Contents 4 0 R
/Resources <<
  /Font <<
    /F1 <<
      /Type /Font
      /Subtype /Type1
      /BaseFont /Times-Roman
    >>
  >>
>>
>>
endobj

4 0 obj
<<
/Length 44
>>
stream
BT
/F1 12 Tf
50 750 Td
(Contenido de prueba para RAG) Tj
ET
endstream
endobj

xref
0 5
0000000000 65535 f 
0000000010 00000 n 
0000000053 00000 n 
0000000125 00000 n 
0000000348 00000 n 
trailer
<<
/Size 5
/Root 1 0 R
>>
startxref
442
%%EOF
"@

# Crear archivo temporal
$tempFile = Join-Path $env:TEMP "test-document.pdf"
[System.IO.File]::WriteAllText($tempFile, $testPdfContent)

Write-Host "Archivo PDF de prueba creado: $tempFile" -ForegroundColor Yellow

# Probar la subida
try {
    Write-Host "Subiendo archivo PDF..." -ForegroundColor Yellow
    
    $form = @{
        file = Get-Item -Path $tempFile
        course_id = "test-matematicas-pdf"
        section = "pdf-testing"
    }
    
    $response = Invoke-WebRequest -Uri "http://localhost:8000/files/upload" -Method Post -Form $form
    
    Write-Host "✅ Respuesta del servidor:" -ForegroundColor Green
    Write-Host $response.Content -ForegroundColor White
    
    # Verificar el almacenamiento
    Write-Host "`n=== Verificando almacenamiento ===" -ForegroundColor Green
    $storageResponse = Invoke-WebRequest -Uri "http://localhost:8000/debug/course/test-matematicas-pdf" -Method Get
    Write-Host $storageResponse.Content -ForegroundColor White
    
} catch {
    Write-Host "❌ Error en la subida: $($_.Exception.Message)" -ForegroundColor Red
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        Write-Host "Detalles del error: $responseBody" -ForegroundColor Red
    }
} finally {
    # Limpiar archivo temporal
    if (Test-Path $tempFile) {
        Remove-Item $tempFile -Force
        Write-Host "Archivo temporal eliminado" -ForegroundColor Gray
    }
}

Write-Host "`n=== Verificación completa ===" -ForegroundColor Green
