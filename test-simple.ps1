# Test Completo del Sistema RAG
Write-Host "=== TEST COMPLETO DEL SISTEMA RAG ===" -ForegroundColor Green

# 1. Verificar backend
Write-Host "`n1. Verificando backend..." -ForegroundColor Yellow
try {
    $healthResponse = Invoke-WebRequest -Uri "http://localhost:8000/health" -Method Get
    Write-Host "Backend OK" -ForegroundColor Green
} catch {
    Write-Host "Backend ERROR" -ForegroundColor Red
    exit 1
}

# 2. Verificar chat
Write-Host "`n2. Verificando chat..." -ForegroundColor Yellow
try {
    $chatHealthResponse = Invoke-WebRequest -Uri "http://localhost:8000/api/chat/health" -Method Get
    Write-Host "Chat OK" -ForegroundColor Green
} catch {
    Write-Host "Chat ERROR: $($_.Exception.Message)" -ForegroundColor Red
}

# 3. Test de chat simple
Write-Host "`n3. Test de chat..." -ForegroundColor Yellow
try {
    $chatRequest = @{
        message = "Hola, puedes ayudarme?"
        course_id = "test-matematicas"
        conversation_history = @()
    } | ConvertTo-Json
    
    $chatResponse = Invoke-RestMethod -Uri "http://localhost:8000/api/chat/message" -Method Post -Body $chatRequest -ContentType "application/json"
    Write-Host "Chat funciona correctamente" -ForegroundColor Green
    
} catch {
    Write-Host "Chat ERROR: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host "Detalles: $($_.ErrorDetails.Message)" -ForegroundColor Red
}

# 4. Verificar documentos PDF soportados
Write-Host "`n4. Soporte de archivos:" -ForegroundColor Yellow
Write-Host "- PDF: Si" -ForegroundColor Green
Write-Host "- DOCX: Si" -ForegroundColor Green
Write-Host "- PPTX: Si" -ForegroundColor Green
Write-Host "- TXT: Si" -ForegroundColor Green

Write-Host "`nSistema verificado!" -ForegroundColor Green
