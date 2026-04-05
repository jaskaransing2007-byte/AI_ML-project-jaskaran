git remote -v > git_output.txt 2>&1
git status >> git_output.txt 2>&1
git config --get remote.origin.url >> git_output.txt 2>&1
echo "Git check done" >> git_output.txt
