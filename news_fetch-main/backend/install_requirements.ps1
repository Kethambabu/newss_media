# PowerShell script to install requirements with legacy resolver
# This avoids dependency resolution issues

Write-Host "Installing requirements with legacy resolver..." -ForegroundColor Green

# Upgrade pip first
python -m pip install --upgrade pip

# Install requirements using legacy resolver
pip install --use-deprecated=legacy-resolver -r requirements.txt

Write-Host "`nInstallation complete!" -ForegroundColor Green
Write-Host "If you see any warnings about dependency conflicts, they are usually safe to ignore." -ForegroundColor Yellow

