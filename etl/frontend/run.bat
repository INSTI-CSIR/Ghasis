@echo off
REM ISO 28258 ETL Frontend Launcher for Windows
REM Double-click this file to start the ETL interface

echo ========================================
echo   ISO 28258 ETL - Data Import Tool
echo ========================================
echo.

REM Navigate to the etl directory (parent of frontend)
cd /d "%~dp0.."

REM Check if uv is installed
where uv >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Installing uv package manager...
    pip install uv
    if %ERRORLEVEL% NEQ 0 (
        echo.
        echo ERROR: Failed to install uv. Please ensure Python and pip are installed.
        echo.
        pause
        exit /b 1
    )
)

echo Installing dependencies...
uv sync
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Failed to install dependencies.
    echo.
    pause
    exit /b 1
)

REM Skip Streamlit onboarding email prompt
if not exist "%USERPROFILE%\.streamlit" mkdir "%USERPROFILE%\.streamlit"
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
    echo [general] > "%USERPROFILE%\.streamlit\credentials.toml"
    echo email = "" >> "%USERPROFILE%\.streamlit\credentials.toml"
)

echo.
echo Starting ISO 28258 ETL interface...
echo The application will open in your web browser.
echo.
echo ========================================
echo   KEEP THIS WINDOW OPEN
echo ========================================
echo The ETL tool runs in this window.
echo To stop: use the Stop button in the app
echo          or press Ctrl+C here
echo ========================================
echo.

uv run streamlit run frontend/app.py --browser.gatherUsageStats false --client.toolbarMode minimal

pause
