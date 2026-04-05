@echo off
echo Start clone...
git clone https://github.com/jaskaransing2007-byte/AI_ML-project-jaskaran.git project-repo
if errorlevel 1 (
    echo Clone failed.
    exit /b 1
)
echo Copying file...
copy /Y main.py project-repo\main.py
cd project-repo
echo Adding...
git add .
echo Committing...
git commit -m "Update AI Gym Instructor"
echo Pushing...
git push
echo Done.
