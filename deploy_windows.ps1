$ErrorActionPreference = "Stop"

Write-Host "==============================================================" -ForegroundColor Cyan
Write-Host "  SecureChain Network & Security - Fast GNS3 Auto-Deployer    " -ForegroundColor Cyan
Write-Host "==============================================================" -ForegroundColor Cyan
Write-Host ""

foreach ($tool in @("ssh", "scp", "tar")) {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) {
        Write-Host "[ERROR] Required Windows tool '$tool' was not found." -ForegroundColor Red
        Write-Host "Enable 'OpenSSH Client' in Windows Settings -> Apps -> Optional Features, then re-run." -ForegroundColor Yellow
        exit 1
    }
}

Write-Host "Make sure GNS3 GUI is open and your GNS3 VM is running (green)." -ForegroundColor Yellow
$vmIp = (Read-Host "Enter your GNS3 VM IP address (e.g. 192.168.237.128)").Trim()

if ([string]::IsNullOrWhiteSpace($vmIp)) {
    Write-Host "[ERROR] You must enter a valid GNS3 VM IP address." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "[1/3] Checking connection to GNS3 VM ($vmIp)..." -ForegroundColor Green
$tcp = Test-NetConnection -ComputerName $vmIp -Port 22 -WarningAction SilentlyContinue
if (-not $tcp.TcpTestSucceeded) {
    Write-Host "[ERROR] Cannot reach SSH (port 22) on $vmIp." -ForegroundColor Red
    Write-Host "Make sure GNS3 VM is powered on and double-check the IP on its screen." -ForegroundColor Yellow
    exit 1
}

$tempArchive = Join-Path $env:TEMP "securechain_working_upload.tar.gz"
if (Test-Path $tempArchive) { Remove-Item $tempArchive -Force }

Write-Host "[2/3] Uploading project files to GNS3 VM..." -ForegroundColor Green
Write-Host ">>> Type password: gns3 (it will NOT appear as you type) and press Enter." -ForegroundColor Yellow
Write-Host ""

tar -czf $tempArchive -C $PSScriptRoot --exclude="*.bat" --exclude="*.ps1" .
scp -o StrictHostKeyChecking=no -o UserKnownHostsFile=NUL $tempArchive "gns3@${vmIp}:~/securechain_working_upload.tar.gz"
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Upload failed. Make sure the password is 'gns3'." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "[3/3] Deploying GNS3 topology & configuring all 37 devices via Ansible (~1-2 minutes)..." -ForegroundColor Green
Write-Host ">>> Type password: gns3 one more time and press Enter." -ForegroundColor Yellow
Write-Host ""

$remoteCmd = 'rm -rf ~/securechain-network-iac && mkdir -p ~/securechain-network-iac && tar -xzf ~/securechain_working_upload.tar.gz -C ~/securechain-network-iac && cd ~/securechain-network-iac && chmod +x run_all.sh scripts/setup_env.sh scripts/build_topology.py scripts/exec_node.sh && bash ./run_all.sh'

ssh -t -o StrictHostKeyChecking=no -o UserKnownHostsFile=NUL "gns3@${vmIp}" $remoteCmd
$exitCode = $LASTEXITCODE

if (Test-Path $tempArchive) { Remove-Item $tempArchive -Force }

Write-Host ""
if ($exitCode -eq 0) {
    Write-Host "==============================================================" -ForegroundColor Green
    Write-Host "  ALL DONE! Now open GNS3 GUI on Windows:" -ForegroundColor Green
    Write-Host "  File -> Open Project -> SecureChain-Warehouse-IaC" -ForegroundColor Green
    Write-Host "==============================================================" -ForegroundColor Green
} else {
    Write-Host "[ERROR] Deployment stopped with exit code $exitCode. Scroll up to see the exact error message." -ForegroundColor Red
}
