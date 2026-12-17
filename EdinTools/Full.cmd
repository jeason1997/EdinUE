@echo off
setlocal
if "%~1"=="" (call "%~f0" build & exit /b)
cd /d "%~dp0.."
if not defined BLENDER if exist "%ProgramFiles%\Blender Foundation\Blender 5.2\blender.exe" set "BLENDER=%ProgramFiles%\Blender Foundation\Blender 5.2\blender.exe"
if not defined UE_CMD for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine\5.8" /v InstalledDirectory 2^>nul') do set "UE_CMD=%%B\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
if not exist "Work\venv\Scripts\python.exe" (
  py -3.12 -m venv Work\venv
  if errorlevel 1 exit /b 1
)
"Work\venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 exit /b 1
if /i "%~1"=="zones" (
  "Work\venv\Scripts\python.exe" -m pip install embreex==4.4.0.post1
  if errorlevel 1 exit /b 1
)
"Work\venv\Scripts\python.exe" EdinTools\faithful\run.py %*
exit /b %errorlevel%
