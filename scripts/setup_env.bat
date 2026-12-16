@echo off
REM ============================================================================
REM  Student Performance Analysis - create the project virtual environment
REM  Double-click this file on a new computer (Python 3.12 must be installed).
REM  It creates .venv in the project folder and installs requirements.txt.
REM  Running it again on an existing .venv just re-checks and repairs packages.
REM ============================================================================
setlocal
title Student Performance Analysis - Environment setup
cd /d "%~dp0.."

set "VENV=%CD%\.venv"
set "PY=%VENV%\Scripts\python.exe"

echo.
echo  Student Performance Analysis - environment setup
echo  Project folder: %CD%
echo.

if not exist "requirements.txt" goto :no_requirements

REM ---- Path length -----------------------------------------------------------
REM Some JupyterLab files sit about 165 characters deep inside .venv. Without Windows long-path support,
REM a project path longer than about 90 characters makes pip fail with "No such file or directory".
set "PATHCHECK=OK"
for /f "usebackq delims=" %%L in (`powershell -NoProfile -Command "$n = (Get-Location).Path.Length; $lp = (Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem' -Name LongPathsEnabled -ErrorAction SilentlyContinue).LongPathsEnabled; if ($n -gt 85 -and $lp -ne 1) { 'LONG' } else { 'OK' }"`) do set "PATHCHECK=%%L"
if "%PATHCHECK%"=="LONG" goto :path_too_long

if exist "%PY%" (
    echo  [INFO] .venv already exists - packages will be checked and repaired if needed.
    goto :install
)

REM ---- Find Python 3.12 ------------------------------------------------------
set "BASE="
py -3.12 -c "import sys" >nul 2>&1
if not errorlevel 1 set "BASE=py -3.12"
if not defined BASE (
    python -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)" >nul 2>&1
    if not errorlevel 1 set "BASE=python"
)
if not defined BASE goto :no_python

echo  [1/3] Creating the virtual environment with: %BASE%
%BASE% -m venv "%VENV%"
if errorlevel 1 goto :venv_failed

:install
echo  [2/3] Installing packages from requirements.txt (a few minutes, needs internet)...
"%PY%" -m pip install --upgrade pip
if errorlevel 1 goto :pip_failed
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto :pip_failed

echo  [3/3] Checking the installation...
"%PY%" -c "import pandas, numpy, scipy, matplotlib, seaborn, sklearn, statsmodels, jupyterlab, ipykernel, streamlit, altair, pyarrow; print('       All packages import correctly. Python', __import__('sys').version.split()[0])"
if errorlevel 1 goto :pip_failed

echo.
echo  [DONE] The environment is ready.
echo         Dashboard: double-click RUN_PROJECT.bat
echo         Notebook:  double-click RUN_NOTEBOOK.bat
echo.
pause
exit /b 0

:no_requirements
echo  [ERROR] requirements.txt not found in %CD%
echo  Keep this script inside the project's scripts folder.
echo.
pause
exit /b 1

:path_too_long
echo  [ERROR] The project folder path is too long for Windows without long-path support:
echo          %CD%
echo.
echo  Some package files would exceed the 260-character Windows path limit and the installation
echo  would fail. Fix it with ONE of these, then run this file again:
echo    1. Move the project folder to a shorter path, for example C:\StudentPerformance
echo       or your Desktop.
echo    2. Enable Windows long paths: open PowerShell as Administrator and run
echo       New-ItemProperty -Path HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem -Name LongPathsEnabled -Value 1 -PropertyType DWORD -Force
echo       then restart the computer.
echo.
pause
exit /b 1

:no_python
echo  [ERROR] Python 3.12 was not found.
echo.
echo  Install Python 3.12 (64-bit) from https://www.python.org/downloads/
echo  and keep the "py launcher" option ticked, then run this file again.
echo.
pause
exit /b 1

:venv_failed
echo  [ERROR] Could not create the virtual environment in %VENV%
echo  Check that the folder is writable and that no program is using it.
echo.
pause
exit /b 1

:pip_failed
echo.
echo  [ERROR] Package installation or the import check failed. See the messages above.
echo  Common causes: no internet connection, or "No such file or directory" because the project
echo  path is too long - move the project to a shorter folder such as C:\StudentPerformance.
echo  Then run this file again.
echo.
pause
exit /b 1
