"""
Force restart server script
This will help identify and restart the server
"""
import subprocess
import sys
import os
import time
import signal

print("=" * 80)
print("FORCE SERVER RESTART")
print("=" * 80)

# Find and kill uvicorn processes
print("\n[1] Finding uvicorn processes...")
try:
    result = subprocess.run(
        ["powershell", "-Command", "Get-Process | Where-Object {$_.ProcessName -like '*python*'} | Select-Object Id, ProcessName, CommandLine"],
        capture_output=True,
        text=True,
        timeout=10
    )
    print(result.stdout)
except Exception as e:
    print(f"   Could not find processes: {e}")

print("\n[2] Instructions to restart:")
print("   1. Find the terminal where uvicorn is running")
print("   2. Press Ctrl+C to stop it")
print("   3. Run: cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
print("\n[3] After restart, test with:")
print("   python -c \"import requests; r = requests.get('http://localhost:8000/api/v1/news/feed'); print(f'Status: {r.status_code}')\"")

print("\n" + "=" * 80)

