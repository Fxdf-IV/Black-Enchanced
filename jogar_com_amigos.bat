@echo off
setlocal
title Black Enhanced Online - Jogar com amigos
cd /d "%~dp0"
set "PORT=8090"

echo.
echo   Black Enhanced Online - jogar com amigos
echo   ================================================
echo.

if not exist out\web\black_enhanced.wasm (
    echo   A versao web ainda nao foi compilada: falta out\web\black_enhanced.wasm
    goto :end
)

set "PY="
python -c "import sys" >nul 2>nul && set "PY=python"
if not defined PY py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
if not defined PY (
    echo   Python 3 nao encontrado. Instale em https://www.python.org/downloads/
    goto :end
)

call :findcf
if defined CF goto :server
echo   Falta o cloudflared, programa gratuito da Cloudflare que cria o link para os amigos.
choice /c SN /n /m "  Instalar agora com o winget? [S/N] "
if errorlevel 2 goto :end
winget install --id Cloudflare.cloudflared -e
call :findcf
if not defined CF (
    echo   Instalacao nao encontrada. Feche esta janela e abra o arquivo de novo.
    goto :end
)

:server
echo   [1/2] Iniciando o servidor do jogo em outra janela...
start "BLACK - servidor (feche para encerrar)" cmd /k %PY% tools\serve_web.py --port %PORT% --friends
timeout /t 3 /nobreak >nul

rem So abre o link se o servidor da porta recusar arquivos do jogo a quem vem de fora.
set "CODE="
for /f %%c in ('curl.exe -s -o nul -w "%%{http_code}" -H "Host: teste.invalid" http://127.0.0.1:%PORT%/game_assets/default.xbe') do set "CODE=%%c"
if not "%CODE%"=="403" (
    echo   O servidor protegido nao respondeu na porta %PORT%. Nada foi exposto.
    echo   Veja a outra janela, feche-a e tente de novo.
    goto :end
)

echo   [2/2] Criando o link publico temporario...
echo.
echo   VOCE joga em:      http://127.0.0.1:%PORT%/
echo   AMIGOS entram em:  o endereco https://....trycloudflare.com que aparece abaixo
echo.
echo   Mande o endereco e o codigo da sala so para quem vai jogar.
echo   Para encerrar: feche esta janela e a do servidor.
echo.
start "" http://127.0.0.1:%PORT%/
"%CF%" tunnel --url http://127.0.0.1:%PORT%

:end
echo.
pause
exit /b

:findcf
set "CF="
for /f "delims=" %%i in ('where cloudflared 2^>nul') do if not defined CF set "CF=%%i"
if not defined CF if exist "%ProgramFiles(x86)%\cloudflared\cloudflared.exe" set "CF=%ProgramFiles(x86)%\cloudflared\cloudflared.exe"
if not defined CF if exist "%ProgramFiles%\cloudflared\cloudflared.exe" set "CF=%ProgramFiles%\cloudflared\cloudflared.exe"
if not defined CF if exist "%LOCALAPPDATA%\Microsoft\WinGet\Links\cloudflared.exe" set "CF=%LOCALAPPDATA%\Microsoft\WinGet\Links\cloudflared.exe"
exit /b
