@echo off
REM Neon Type Defender - Windows дээр ажиллуулах
REM Анх удаа ажиллуулахад virtual environment үүсгэж pygame суулгана.
REM Дараа дарахад шууд тоглоом нээгдэнэ.

chcp 65001 >nul
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Virtual environment үүсгэж байна...
    py -m venv .venv 2>nul || python -m venv .venv
    if not exist ".venv\Scripts\python.exe" (
        echo.
        echo Python олдсонгүй. python.org-оос Python 3.10+ суулгаад дахин оролдоно уу.
        echo Суулгахдаа "Add Python to PATH" гэсэн хайрцгийг чагтлах хэрэгтэй.
        pause
        exit /b 1
    )
    echo pygame суулгаж байна...
    ".venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
)

REM Ангид тараахаас өмнө нэг удаа шалгах: run_windows.bat check
if /i "%~1"=="check" (
    ".venv\Scripts\python.exe" src\main.py --check
    pause
    exit /b 0
)

".venv\Scripts\python.exe" src\main.py
if errorlevel 1 pause
