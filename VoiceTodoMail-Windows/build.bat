@echo off
echo ========================================
echo VoiceTodoMail - EXE Builder
echo ========================================
echo.

REM Controleer of Python is geinstalleerd
python --version >nul 2>&1
if errorlevel 1 (
    echo FOUT: Python is niet geinstalleerd of niet in PATH
    echo Download Python van https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] Dependencies installeren...
pip install -r requirements.txt
if errorlevel 1 (
    echo FOUT: Kon dependencies niet installeren
    pause
    exit /b 1
)

echo.
echo [2/3] EXE bouwen met PyInstaller...
pyinstaller --onefile --windowed --name VoiceTodoMail --icon=NONE voicetodomail.py
if errorlevel 1 (
    echo FOUT: Kon EXE niet bouwen
    pause
    exit /b 1
)

echo.
echo [3/3] Opruimen...
rmdir /s /q build 2>nul
del /q VoiceTodoMail.spec 2>nul

echo.
echo ========================================
echo SUCCES! EXE bestand gemaakt.
echo.
echo Je vindt de EXE in: dist\VoiceTodoMail.exe
echo ========================================
echo.
pause
