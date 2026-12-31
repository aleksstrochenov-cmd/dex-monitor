@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "repo=https://github.com/aleksstrochenov-cmd/dex-monitor.git"
set "base=%CD:\=/%"
git -c safe.directory="%base%" rev-parse --verify refs/heads/main || goto failed
python -m unittest -q || goto failed
git -c safe.directory="%base%" push "%repo%" refs/heads/main:refs/heads/main || goto failed
echo Published. Check the first workflow run in your browser.
start "" "https://github.com/aleksstrochenov-cmd/dex-monitor/actions"
exit /b 0
:failed
echo Publication failed. Keep the error above for diagnostics.
pause
exit /b 1
