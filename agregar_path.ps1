# Script para agregar el directorio de Python Scripts al PATH
# Ejecutar como Administrador si es necesario

$adkPath = "$env:APPDATA\Python\Python313\Scripts"
$currentPath = [Environment]::GetEnvironmentVariable("Path", "User")

# Verificar si el directorio existe
if (Test-Path $adkPath) {
    Write-Host "Directorio encontrado: $adkPath" -ForegroundColor Green
    
    # Verificar si ya está en el PATH
    if ($currentPath -notlike "*$adkPath*") {
        Write-Host "Agregando al PATH del usuario..." -ForegroundColor Yellow
        
        # Agregar al PATH del usuario (permanente)
        $newPath = $currentPath + ";" + $adkPath
        [Environment]::SetEnvironmentVariable("Path", $newPath, "User")
        
        Write-Host "✓ PATH actualizado correctamente" -ForegroundColor Green
        Write-Host "Reinicia tu terminal o PowerShell para que los cambios surtan efecto." -ForegroundColor Cyan
    } else {
        Write-Host "El directorio ya está en el PATH." -ForegroundColor Yellow
    }
} else {
    Write-Host "Error: El directorio no existe: $adkPath" -ForegroundColor Red
}

# Actualizar PATH de la sesión actual
$env:Path += ";$adkPath"
Write-Host "PATH de la sesión actual actualizado." -ForegroundColor Green

