@echo off
chcp 65001 > nul
title Actualizar Control de Pesos - Camposol
cd /d "%~dp0"
python "%~dp0actualizar_y_subir.py"
echo.
pause
