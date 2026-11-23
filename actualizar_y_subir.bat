@echo off
chcp 65001 > nul
title Actualizar Base de Datos y Sincronizar con GitHub - Camposol
echo ============================================================
echo   Sincronización de Control de Pesos a la Web (GitHub/Vercel)
echo ============================================================
echo.

echo [1/3] Leyendo Excel 'Data pesos.xlsx' y actualizando base de datos...
python -c "import data_engine; data_engine.sync_database_if_needed(force=True)"
if %errorlevel% neq 0 (
    echo [ERROR] Ocurrió un error al procesar el archivo Excel. Verifica que el archivo no esté dañado o bloqueado.
    pause
    exit /b %errorlevel%
)
echo [OK] Base de datos actualizada con éxito.
echo.

echo [2/3] Preparando cambios para GitHub...
git add data_pesos.db
git commit -m "Actualizar base de datos desde Data pesos.xlsx"
if %errorlevel% neq 0 (
    echo [AVISO] No se detectaron cambios nuevos para subir o ya estaban subidos.
) else (
    echo [OK] Cambios guardados localmente.
)
echo.

echo [3/3] Subiendo cambios a GitHub (Vercel actualizará la app web automáticamente)...
git push origin master
if %errorlevel% neq 0 (
    echo [ERROR] No se pudo conectar a GitHub o falló el push.
    pause
    exit /b %errorlevel%
)

echo.
echo ============================================================
echo   ¡PROCESO COMPLETADO EXITOSAMENTE!
echo   La aplicación web se actualizará en 1-2 minutos en Vercel.
echo ============================================================
echo.
pause
