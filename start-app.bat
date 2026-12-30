@echo off
setlocal

set "ROOT=%~dp0"
set "PYTHON_EXE="
set "PYTHON_ARGS="

call :try_python "%ROOT%backend\.venv\Scripts\python.exe"
call :try_python "%ROOT%backend\.venv312\Scripts\python.exe"
call :try_python "%ROOT%backend\.venv-run\Scripts\python.exe"

if not defined PYTHON_EXE (
    where py >nul 2>&1
    if not errorlevel 1 (
        set "PYTHON_EXE=py"
        set "PYTHON_ARGS=-3"
    )
)
if not defined PYTHON_EXE (
    where python >nul 2>&1
    if not errorlevel 1 set "PYTHON_EXE=python"
)
if not defined PYTHON_EXE goto :python_missing

"%PYTHON_EXE%" %PYTHON_ARGS% -c "import sys; assert sys.version_info >= (3, 11); import fastapi, uvicorn, sqlalchemy, pydantic_settings" >nul 2>&1
if errorlevel 1 goto :backend_dependencies_missing

where npm >nul 2>&1
if errorlevel 1 goto :node_missing
if not exist "%ROOT%frontend\node_modules" goto :frontend_dependencies_missing
if not exist "%ROOT%backend\.env" if not defined SECRET_KEY goto :backend_config_missing

echo Starting Mentora AI...
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:5173
echo Close the backend and frontend terminal windows to stop the app.
echo.

powershell -NoProfile -Command "try { $health = Invoke-RestMethod -Uri 'http://localhost:8000/health' -TimeoutSec 2; if ($health.status -eq 'healthy') { exit 0 } } catch {}; exit 1" >nul 2>&1
if errorlevel 1 (
    start "Mentora AI Backend" /D "%ROOT%backend" cmd /k ""%PYTHON_EXE%" %PYTHON_ARGS% "%ROOT%run-backend.py""
) else (
    echo Reusing the backend already running at http://localhost:8000
)
powershell -NoProfile -Command "try { $page = Invoke-WebRequest -Uri 'http://localhost:5173' -UseBasicParsing -TimeoutSec 2; if ($page.Content -match '/@vite/client') { exit 0 } } catch {}; exit 1" >nul 2>&1
if errorlevel 1 (
    start "Mentora AI Frontend" /D "%ROOT%frontend" cmd /k "npm run dev -- --open"
) else (
    echo Reusing the frontend already running at http://localhost:5173
    start "" "http://localhost:5173"
)
pause
exit /b 0

:try_python
if defined PYTHON_EXE exit /b 0
if not exist "%~1" exit /b 0
"%~1" -c "import sys; assert sys.version_info >= (3, 11); import fastapi, uvicorn, sqlalchemy, pydantic_settings" >nul 2>&1
if errorlevel 1 exit /b 0
set "PYTHON_EXE=%~1"
exit /b 0

:python_missing
echo Python was not found. Install Python 3.11 or newer and try again.
goto :failed

:backend_dependencies_missing
echo Backend Python dependencies are missing.
echo Install them with:
echo "%PYTHON_EXE%" %PYTHON_ARGS% -m pip install -r "%ROOT%backend\requirements.txt"
goto :failed

:node_missing
echo Node.js and npm were not found. Install Node.js 18 or newer and try again.
goto :failed

:frontend_dependencies_missing
echo Frontend packages are missing.
echo Install them with: cd /d "%ROOT%frontend" ^&^& npm install
goto :failed

:backend_config_missing
echo Backend configuration is missing.
echo Create "%ROOT%backend\.env" with SECRET_KEY and DATABASE_URL, or set SECRET_KEY in the environment.
goto :failed

:failed
echo.
pause
exit /b 1
