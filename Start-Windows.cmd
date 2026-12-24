@echo off
setlocal
pushd "%~dp0" || exit /b 1
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -I -X utf8 -B start.py
goto done
:python
where python >nul 2>nul
if errorlevel 1 goto missing
python -I -X utf8 -B start.py
goto done
:missing
echo Please install Python 3.10+ and add it to PATH.
popd
if not defined AIBU_TEST pause
exit /b 1
:done
set "rc=%errorlevel%"
popd
if not defined AIBU_TEST pause
exit /b %rc%
