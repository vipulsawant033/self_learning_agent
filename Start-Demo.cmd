@echo off
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
if exist "%LocalAppData%\Python\bin\python.exe" (
  "%LocalAppData%\Python\bin\python.exe" -c "import sys; sys.exit(sys.version_info < (3,11))" >nul 2>&1
  if not errorlevel 1 (
    "%LocalAppData%\Python\bin\python.exe" planner.py demo
    goto finish
  )
)
py -3 -c "import sys; sys.exit(sys.version_info < (3,11))" >nul 2>&1
if not errorlevel 1 (
  py -3 planner.py demo
  goto finish
)
python -c "import sys; sys.exit(sys.version_info < (3,11))" >nul 2>&1
if not errorlevel 1 (
  python planner.py demo
  goto finish
)
echo Install Python 3.11 or newer and try again.
pause
exit /b 1
:finish
if errorlevel 1 (
  echo Unable to start demo. Try python planner.py demo --port 8767
  pause
  exit /b 1
)
