@echo off
echo ==========================================
echo   Resumen de X
echo ==========================================
echo.

echo [1/3] Preparando el navegador Chrome...
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\ChromeData" "https://x.com/home"

echo [2/3] Dando 3 segundos para que Chrome abra correctamente...
timeout /t 3 /nobreak >nul

echo [3/3] Ejecutando el Robot Lector...
echo ------------------------------------------
python twitter_scraper.py
echo ------------------------------------------

echo.
echo Presiona cualquier tecla para cerrar esta ventana...
pause >nul
