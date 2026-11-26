@echo off
title LeafTrack-SG GitHub Push
cd /d "c:\Users\AQSA\crop disease\LeafTrack-SG"

echo.
echo ============================================================
echo  LeafTrack-SG - Push to GitHub
echo  Repository: https://github.com/sdnaziya/Leaftrack-sg
echo ============================================================
echo.

echo [Step 1] Checking git status...
git status
echo.

echo [Step 2] Checking remote...
git remote -v
echo.

echo [Step 3] Removing large zip file from git tracking...
git rm --cached plantvillage-dataset.zip --ignore-unmatch 2>nul
echo.

echo [Step 4] Removing large data folders from git tracking...
git rm -r --cached data/ --ignore-unmatch 2>nul
git rm -r --cached venv/ --ignore-unmatch 2>nul
git rm -r --cached models\classifier\*.keras --ignore-unmatch 2>nul
git rm -r --cached models\segmentation\*.keras --ignore-unmatch 2>nul
echo.

echo [Step 5] Staging all project files...
git add -A
echo.

echo [Step 6] Staged files:
git status --short
echo.

echo [Step 7] Committing...
git commit -m "Initial LeafTrack-SG Project Upload"
echo.

echo [Step 8] Pushing to GitHub...
echo.
echo NOTE: If asked for credentials:
echo   Username: sdnaziya
echo   Password: your Personal Access Token (not your GitHub password)
echo   Get token from: https://github.com/settings/tokens
echo.

git push origin main

echo.
if %ERRORLEVEL% == 0 (
    echo ============================================================
    echo  SUCCESS! Project is live at:
    echo  https://github.com/sdnaziya/Leaftrack-sg
    echo ============================================================
) else (
    echo ============================================================
    echo  Push failed. Trying with --force...
    echo ============================================================
    git push origin main --force
)

echo.
pause
