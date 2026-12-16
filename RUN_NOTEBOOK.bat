@echo off
REM ============================================================================
REM  Student Performance Analysis - open the analysis notebook in Jupyter Lab
REM  Double-click this file. Jupyter starts with the PROJECT FOLDER as its root,
REM  so the notebook's relative paths (student\, outcomes_v2\) resolve correctly.
REM  Close this window to stop Jupyter.
REM ============================================================================
setlocal
title Student Performance Analysis - Jupyter Lab
cd /d "%~dp0"

set "PY=%CD%\.venv\Scripts\python.exe"
set "NB=StudentPerformance_UCI_Analysis_v2.ipynb"

echo.
echo  Student Performance Analysis - Jupyter Lab
echo  Project folder: %CD%
echo.

if not exist "%PY%" goto :no_venv

"%PY%" -c "import jupyterlab, ipykernel, pandas, scipy, sklearn, statsmodels" >nul 2>&1
if errorlevel 1 goto :no_packages

if not exist "%NB%" goto :no_notebook
if not exist "student\student-mat.csv" goto :no_data

echo  [OK] Environment, notebook and data found.
echo  Opening %NB% ...
echo  NOTE: "Run All" overwrites the files in outcomes_v2\ (the dashboard reads them).
echo  To stop Jupyter: close this window or press Ctrl+C twice.
echo.
"%PY%" -m jupyter lab "%NB%" --ServerApp.root_dir="%CD%"
if errorlevel 1 (
    echo.
    echo  [ERROR] Jupyter stopped with an error. See the messages above.
    pause
    exit /b 1
)
exit /b 0

:no_venv
echo  [ERROR] The virtual environment was not found:
echo          %PY%
echo.
echo  Fix: double-click scripts\setup_env.bat to create it, then run this file again.
echo.
pause
exit /b 1

:no_packages
echo  [ERROR] The notebook packages are missing or broken in .venv
echo          (jupyterlab, ipykernel, pandas, scipy, scikit-learn, statsmodels).
echo.
echo  Fix: double-click scripts\setup_env.bat to reinstall the requirements.
echo.
pause
exit /b 1

:no_notebook
echo  [ERROR] Notebook not found: %NB%
echo  Make sure this file is inside the project folder.
echo.
pause
exit /b 1

:no_data
echo  [ERROR] Raw data not found: student\student-mat.csv
echo  The notebook reads its data from the student folder inside the project folder.
echo.
pause
exit /b 1
