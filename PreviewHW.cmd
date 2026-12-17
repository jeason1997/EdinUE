@echo off
setlocal
cd /d "%~dp0"
if not exist "Content\FullView.umap" (
 echo FullView missing. Run EdinTools\Full.cmd build first.
 exit /b 1
)
if defined UE_CMD for %%I in ("%UE_CMD%") do set "EDITOR=%%~dpIUnrealEditor.exe"
if not defined EDITOR for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\EpicGames\Unreal Engine\5.8" /v InstalledDirectory 2^>nul') do set "EDITOR=%%B\Engine\Binaries\Win64\UnrealEditor.exe"
if not defined EDITOR set "EDITOR=%~d0\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%EDITOR%" (
 echo UE 5.8 missing. Set UE_CMD to the path of UnrealEditor-Cmd.exe.
 exit /b 1
)
if /I "%~1"=="--check" exit /b 0
set "MAP=/Game/FullView"
if exist "Content\Zones\Street01.umap" set "MAP=/Game/Zones/Street01"
for %%N in (01 02 03 04 05 06 07 08 09 10 11 12 13 14) do if "%~1"=="%%N" if exist "Content\Zones\Street%%N.umap" set "MAP=/Game/Zones/Street%%N"
if /I "%~1"=="full" set "MAP=/Game/FullView"
start "" "%EDITOR%" "%CD%\EdinUE.uproject" %MAP% -ini:Engine:[/Script/Engine.RendererSettings]:r.GenerateMeshDistanceFields=False -ini:Engine:[SystemSettings]:r.DistanceFields.SupportEvenIfHardwareRayTracingSupported=0
