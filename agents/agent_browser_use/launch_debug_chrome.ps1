
Write-Host "1. Killing all Chrome processes..." -ForegroundColor Yellow
Stop-Process -Name chrome -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

$chromePath = "C:\Program Files\Google\Chrome\Application\chrome.exe"
$mainDataDir = "C:\Users\hp\AppData\Local\Google\Chrome\User Data"
$agentDataDir = "C:\Users\hp\AppData\Local\Google\Chrome\Agent Data"
$port = 9222

# Ensure Agent Data directory exists
if (-not (Test-Path $agentDataDir)) { New-Item -ItemType Directory -Path $agentDataDir }

# Clone the 'Default' profile if it doesn't exist in the Agent Data folder
# This copies your cookies/identity so Upwork recognizes you.
$agentDefaultProfile = Join-Path $agentDataDir "Default"
if (-not (Test-Path $agentDefaultProfile)) {
    Write-Host "2. Cloning your main profile identity (Cookies/History) to Agent Profile..." -ForegroundColor Cyan
    Write-Host "   This may take a moment..."
    $mainDefaultProfile = Join-Path $mainDataDir "Default"
    
    # We use Robocopy as it's faster and handles open files better
    robocopy $mainDefaultProfile $agentDefaultProfile /E /XJ /R:0 /W:0 /NFL /NDL /NJH /NJS
}

Write-Host "3. Launching Chrome with Cloned Profile..." -ForegroundColor Yellow
$process = Start-Process -FilePath $chromePath -ArgumentList "--remote-debugging-port=$port", "--user-data-dir=""$agentDataDir""" -PassThru

Write-Host "4. Verifying connection..." -ForegroundColor Yellow
Start-Sleep -Seconds 3
$conn = Test-NetConnection -ComputerName 127.0.0.1 -Port $port -WarningAction SilentlyContinue

if ($conn.TcpTestSucceeded) {
    Write-Host "`nSUCCESS! Chrome is ready with your identity cloned." -ForegroundColor Green
    Write-Host "You can now run your agent script."
} else {
    Write-Host "`nERROR: Could not open port $port." -ForegroundColor Red
}
