@echo off
REM ============================================================================
REM  Student Performance Analysis - start the Streamlit dashboard
REM  Double-click this file. It uses the project's own .venv and opens
REM  http://localhost:8501 in your browser. Close this window to stop the app.
REM ============================================================================
setlocal
title Student Performance Analysis - Dashboard
cd /d "%~dp0"

set "PY=%CD%\.venv\Scripts\python.exe"
set "PORT=8501"

echo.
echo  Student Performance Analysis - Dashboard
echo  Project folder: %CD%
echo.

REM ---- 1. Virtual environment ------------------------------------------------
if not exist "%PY%" goto :no_venv

REM ---- 2. Required packages --------------------------------------------------
"%PY%" -c "import streamlit, altair, pandas, pyarrow" >nul 2>&1
if errorlevel 1 goto :no_packages

REM ---- 3. Project files ------------------------------------------------------
if not exist "streamlit_app\app.py" goto :no_app
if not exist "outcomes_v2\tables\99_figure_index.csv" goto :no_outputs
if not exist "StudentPerformance_UCI_Analysis_v2.ipynb" goto :no_outputs

REM ---- 4. Already running? ---------------------------------------------------
netstat -ano | findstr /R /C:":%PORT% .*LISTENING" >nul 2>&1
if not errorlevel 1 goto :already_running

REM ---- 5. Start --------------------------------------------------------------
echo  [OK] Environment and project files found.
echo  Starting the dashboard at http://localhost:%PORT% ...
echo  Your browser will open automatically. Keep this window open while you use the app.
echo  To stop the app: close this window or press Ctrl+C.
echo.
REM Open the browser once the server accepts connections (checked every second, up to 60 s). Streamlit
REM itself runs headless, which also skips its first-run e-mail prompt. Set SP_NO_BROWSER=1 to skip the browser.
if not defined SP_NO_BROWSER start "" /b powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -Command "for ($i = 0; $i -lt 60; $i++) { try { $c = New-Object Net.Sockets.TcpClient; $c.Connect('localhost', %PORT%); $c.Close(); Start-Sleep 2; Start-Process 'http://localhost:%PORT%'; break } catch { Start-Sleep 1 } }"
"%PY%" -m streamlit run "streamlit_app\app.py" --server.port %PORT% --server.headless true
if errorlevel 1 (
    echo.
    echo  [ERROR] The dashboard stopped with an error. See the messages above.
    pause
    exit /b 1
)
exit /b 0

REM ---- Error messages --------------------------------------------------------
:no_venv
echo  [ERROR] The virtual environment was not found:
echo          %PY%
echo.
echo  Fix: double-click scripts\setup_env.bat to create it, then run this file again.
echo       Python 3.12 must be installed first: https://www.python.org/downloads/
echo.
pause
exit /b 1

:no_packages
echo  [ERROR] The virtual environment exists, but the dashboard packages are missing
echo          or broken: streamlit, altair, pandas, pyarrow.
echo.
echo  Fix: double-click scripts\setup_env.bat to reinstall the requirements.
echo.
pause
exit /b 1

:no_app
echo  [ERROR] The dashboard code was not found: streamlit_app\app.py
echo.
echo  Make sure this file is inside the project folder, next to the streamlit_app folder.
echo.
pause
exit /b 1

:no_outputs
echo  [ERROR] The analysis outputs or the v2 notebook were not found.
echo          Expected: outcomes_v2\tables\99_figure_index.csv
echo                    StudentPerformance_UCI_Analysis_v2.ipynb
echo.
echo  Restore the outcomes_v2 folder, or re-run the v2 notebook with RUN_NOTEBOOK.bat.
echo.
pause
exit /b 1

:already_running
echo  [INFO] Port %PORT% is already in use - the dashboard is probably already running.
echo         Opening http://localhost:%PORT% in your browser.
echo         If another program uses this port, close it and run this file again.
start "" "http://localhost:%PORT%"
timeout /t 5 >nul
exit /b 0
