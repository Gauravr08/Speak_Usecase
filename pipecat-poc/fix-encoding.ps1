# Fix Pipecat CLI on Windows
# Run this in PowerShell as Administrator

Write-Host "Setting Python encoding to UTF-8..." -ForegroundColor Yellow

# Set environment variables
[System.Environment]::SetEnvironmentVariable('PYTHONIOENCODING', 'utf-8', 'User')
[System.Environment]::SetEnvironmentVariable('PYTHONUTF8', '1', 'User')

Write-Host "Environment variables set!" -ForegroundColor Green
Write-Host ""
Write-Host "Please CLOSE this PowerShell window and open a NEW one." -ForegroundColor Cyan
Write-Host "Then run: python -m pipecatcloud --version" -ForegroundColor Cyan
Write-Host ""
Write-Host "If it still doesn't work, see WINDOWS-FIX.md for alternative solutions." -ForegroundColor Yellow
