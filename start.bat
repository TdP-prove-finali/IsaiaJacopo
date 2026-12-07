@echo off
cd /d "%~dp0"
title Venco Trasporti

set MYSQL_BIN="C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe"

echo ================================================
echo   Venco Trasporti - Gestione flotta e giri
echo ================================================
echo.

sc query MYSQL80 | find "RUNNING" >nul
if errorlevel 1 (
    echo Avvio del servizio MySQL in corso, conferma la richiesta di Windows...
    powershell -NoProfile -Command "Start-Process -FilePath 'net' -ArgumentList 'start MYSQL80' -Verb RunAs -Wait -WindowStyle Hidden"
    timeout /t 3 /nobreak >nul
    sc query MYSQL80 | find "RUNNING" >nul
    if errorlevel 1 (
        echo.
        echo Impossibile avviare MySQL. Esegui start.bat come amministratore
        echo oppure avvia il servizio MYSQL80 da "Servizi" di Windows.
        pause
        exit /b 1
    )
)

echo Installazione librerie...
python -m pip install -r Requirements.txt --quiet
if errorlevel 1 (
    echo Errore durante l'installazione delle librerie.
    pause
    exit /b 1
)

set /p IMPORTA=Vuoi (re)importare il database venco_trasporti? [S/N]:
if /i "%IMPORTA%"=="S" (
    echo Importazione database, inserire la password di root di MySQL:
    %MYSQL_BIN% -u root -p < database\venco_trasporti.sql
    if errorlevel 1 (
        echo Errore durante l'importazione del database.
        pause
        exit /b 1
    )
    echo Database importato correttamente.
)

echo Avvio applicazione...
python main.py
if errorlevel 1 pause
