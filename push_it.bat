@echo off
echo Initializing git... > git_push_log.txt
git init >> git_push_log.txt 2>&1
echo Adding files... >> git_push_log.txt
git add . >> git_push_log.txt 2>&1
echo Committing... >> git_push_log.txt
git commit -m "Auto-push: AI Gym Instructor" >> git_push_log.txt 2>&1
echo Removing old remote... >> git_push_log.txt
git remote remove origin >> git_push_log.txt 2>&1
echo Adding new remote... >> git_push_log.txt
git remote add origin https://github.com/jaskaransing2007-byte/AI_ML-project-jaskaran.git >> git_push_log.txt 2>&1
echo Pushing... >> git_push_log.txt
git push -u origin main >> git_push_log.txt 2>&1
if errorlevel 1 (
    echo Push to main failed, trying master... >> git_push_log.txt
    git push -u origin master >> git_push_log.txt 2>&1
)
echo Done. >> git_push_log.txt
