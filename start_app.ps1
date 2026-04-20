# Start Quiz App with Automatic Monitoring System
# Run this script: powershell -ExecutionPolicy Bypass -File start_app.ps1

Write-Host ""
Write-Host "========================================"
Write-Host "  Autism Quiz App - Automatic Monitor"
Write-Host "========================================"
Write-Host ""

# Check if Python is installed
try {
    python --version 2>$null
} catch {
    Write-Host "Error: Python is not installed or not in PATH"
    Read-Host "Press Enter to exit"
    exit 1
}

# Install dependencies
Write-Host "Installing dependencies..."
python -m pip install -r requirements.txt -q

# Start the Flask server in background
Write-Host ""
Write-Host "Starting Quiz Server..."
Start-Process python -ArgumentList "quiz_server.py" -WindowStyle Minimized

# Wait for server to start
Start-Sleep -Seconds 2

# Open the quiz app in default browser
Write-Host "Opening Quiz App in browser..."
Start-Sleep -Seconds 1
Start-Process "http://localhost:8000/index.html"

# Start local web server for the quiz app
Write-Host ""
Write-Host "Starting Web Server on http://localhost:8000"
Write-Host "Press Ctrl+C to stop the server"
Write-Host ""

python -m http.server 8000
