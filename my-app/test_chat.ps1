# Test del Chat RAG
$uri = "http://localhost:8000/api/chat/message"
$body = @{
    course_id = "test-matematicas"
    message = "¿Qué es una derivada según el contenido del curso?"
    conversation_history = @()
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri $uri -Method Post -Body $body -ContentType "application/json"
    
    Write-Host "✅ Chat RAG funcionando!"
    Write-Host "Respuesta: $($response.response)"
    Write-Host "Fuentes: $($response.sources -join ', ')"
    Write-Host "Timestamp: $($response.timestamp)"
} catch {
    Write-Host "❌ Error: $($_.Exception.Message)"
}
