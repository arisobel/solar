# Define variables
$targetFolder = "dist"
$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$outputFile = "$targetFolder/solar-app-$timestamp.tar"

# Create dist directory if it doesn't exist
if (-not (Test-Path $targetFolder)) {
    New-Item -ItemType Directory -Path $targetFolder | Out-Null
    Write-Host "Created $targetFolder directory." -ForegroundColor Cyan
}

# Files and folders to include in the tar
# We exclude the dist folder itself and the script itself
$includeList = @("app", "captain-definition", "Dockerfile", "README.md")

Write-Host "Generating $outputFile..." -ForegroundColor Yellow

# Use tar.exe (built-in to Windows 10/11)
# -c: create
# -f: filename
tar.exe -cvf $outputFile $includeList

if ($LASTEXITCODE -eq 0) {
    Write-Host "Successfully generated: $outputFile" -ForegroundColor Green
}
else {
    Write-Host "Failed to generate tar file." -ForegroundColor Red
}
