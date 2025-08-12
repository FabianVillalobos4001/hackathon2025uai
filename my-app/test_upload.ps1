# Test de subida de archivo
$uri = "http://localhost:8000/api/files/upload"
$filePath = "archivo_prueba.txt"

# Crear multipart form data
Add-Type -AssemblyName System.Net.Http

$client = New-Object System.Net.Http.HttpClient
$content = New-Object System.Net.Http.MultipartFormDataContent

# Agregar campos del formulario
$content.Add((New-Object System.Net.Http.StringContent("test-matematicas")), "course_id")
$content.Add((New-Object System.Net.Http.StringContent("contenido")), "section")

# Agregar archivo
$fileContent = [System.IO.File]::ReadAllBytes($filePath)
$fileStreamContent = New-Object System.Net.Http.ByteArrayContent(,$fileContent)
$fileStreamContent.Headers.ContentType = [System.Net.Http.Headers.MediaTypeHeaderValue]::Parse("text/plain")
$content.Add($fileStreamContent, "file", "archivo_prueba.txt")

try {
    $response = $client.PostAsync($uri, $content).Result
    $responseContent = $response.Content.ReadAsStringAsync().Result
    
    Write-Host "Status Code: $($response.StatusCode)"
    Write-Host "Response: $responseContent"
} catch {
    Write-Host "Error: $($_.Exception.Message)"
} finally {
    $client.Dispose()
}
