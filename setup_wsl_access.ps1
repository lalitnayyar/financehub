# MyFinanceHub - WSL Port Forwarding Setup
# Run this in PowerShell as Administrator

Write-Host "================================" -ForegroundColor Cyan
Write-Host "MyFinanceHub - WSL Port Forwarding Setup" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Get WSL IP
Write-Host "Getting WSL IP address..." -ForegroundColor Yellow
$wslIP = wsl hostname -I
$wslIP = $wslIP.Trim()
Write-Host "WSL IP: $wslIP" -ForegroundColor Green
Write-Host ""

# Remove existing port forwarding (if any)
Write-Host "Removing existing port forwarding rules..." -ForegroundColor Yellow
netsh interface portproxy delete v4tov4 listenport=8501 listenaddress=0.0.0.0 2>$null
netsh interface portproxy delete v4tov4 listenport=8000 listenaddress=0.0.0.0 2>$null
Write-Host "Done" -ForegroundColor Green
Write-Host ""

# Add port forwarding
Write-Host "Setting up port forwarding..." -ForegroundColor Yellow
Write-Host "  Port 8501 (Frontend) -> $wslIP:8501" -ForegroundColor Cyan
netsh interface portproxy add v4tov4 listenport=8501 listenaddress=0.0.0.0 connectport=8501 connectaddress=$wslIP

Write-Host "  Port 8000 (Backend) -> $wslIP:8000" -ForegroundColor Cyan
netsh interface portproxy add v4tov4 listenport=8000 listenaddress=0.0.0.0 connectport=8000 connectaddress=$wslIP
Write-Host "Done" -ForegroundColor Green
Write-Host ""

# Add firewall rules
Write-Host "Configuring Windows Firewall..." -ForegroundColor Yellow

# Remove existing rules (if any)
Remove-NetFirewallRule -DisplayName "MyFinanceHub Frontend" -ErrorAction SilentlyContinue
Remove-NetFirewallRule -DisplayName "MyFinanceHub Backend" -ErrorAction SilentlyContinue

# Add new rules
New-NetFirewallRule -DisplayName "MyFinanceHub Frontend" -Direction Inbound -LocalPort 8501 -Protocol TCP -Action Allow | Out-Null
New-NetFirewallRule -DisplayName "MyFinanceHub Backend" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow | Out-Null
Write-Host "Done" -ForegroundColor Green
Write-Host ""

# Show current configuration
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Current Port Forwarding Rules:" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
netsh interface portproxy show all
Write-Host ""

# Get Windows IP
$windowsIP = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object {$_.IPAddress -like "192.168.*" -or $_.IPAddress -like "10.*"} | Select-Object -First 1).IPAddress

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Access Information" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "From this Windows machine:" -ForegroundColor Yellow
Write-Host "  Frontend: http://localhost:8501" -ForegroundColor Green
Write-Host "  Backend:  http://localhost:8000" -ForegroundColor Green
Write-Host "  API Docs: http://localhost:8000/docs" -ForegroundColor Green
Write-Host ""
Write-Host "From other devices on network:" -ForegroundColor Yellow
Write-Host "  Frontend: http://${windowsIP}:8501" -ForegroundColor Green
Write-Host "  Backend:  http://${windowsIP}:8000" -ForegroundColor Green
Write-Host "  API Docs: http://${windowsIP}:8000/docs" -ForegroundColor Green
Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Start the application in WSL: ./start_all.sh" -ForegroundColor Cyan
Write-Host "2. Open browser to: http://localhost:8501" -ForegroundColor Cyan
Write-Host ""
