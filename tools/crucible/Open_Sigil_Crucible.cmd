@echo off
rem Sigil Crucible local workbench. AGPLv3; see LICENSE/LICENSE_INDEX.md.
rem No install, Git mutation, test dispatch or backup creation.
echo Sigil Crucible opens at http://127.0.0.1:52911
echo Keep this window open while using the app. Close it or use Stop workbench to stop.
where py >nul 2>nul
if errorlevel 1 goto python
py -3 -B "%~dp0supervisor.py" %*
goto done
:python
python -B "%~dp0supervisor.py" %*
:done
if errorlevel 1 pause
