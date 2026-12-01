@echo off
setlocal
cd /d "%~dp0"
set "ACME=%~1"
if not defined ACME for /f "delims=" %%I in ('where acme.exe 2^>nul') do if not defined ACME set "ACME=%%I"
if not exist "%ACME%" set /p "ACME=Full path to acme.exe: "
set "ACME=%ACME:"=%"
if not exist "%ACME%" (
  echo ACME not found: "%ACME%"
  exit /b 1
)
rem Select a working Python, not just a registered installation.
set "PYEXE="
set "PYARG="
if not "%~2"=="" (
  call :try_python "%~2"
  if not defined PYEXE goto no_python
)
if not defined PYEXE if exist "C:\Python313\python.exe" call :try_python "C:\Python313\python.exe"
if not defined PYEXE call :try_python py -3.13
if not defined PYEXE call :try_python py -3.12
if not defined PYEXE call :try_python py -3.11
if not defined PYEXE call :try_python py -3.10
if not defined PYEXE call :try_python python
if not defined PYEXE call :try_python py -3
if not defined PYEXE goto no_python

echo Selected Python:
"%PYEXE%" %PYARG% -c "import sys; print(sys.executable); print(sys.version)"
"%PYEXE%" %PYARG% "%~dp0build_robots.py" build "%ACME%"
if errorlevel 1 (
  echo ERROR: version 1.0 build failed.
  exit /b 1
)
echo Version 1.0 built in the salida folder. Test BASIC first in VICE.
exit /b 0

:try_python
"%~1" %~2 -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >nul 2>&1
if errorlevel 1 exit /b 1
set "PYEXE=%~1"
set "PYARG=%~2"
exit /b 0

:no_python
echo ERROR: no working Python 3.8 or later was found.
echo Registered installations:
py -0p
echo You may specify the path to python.exe as the second argument.
exit /b 1
