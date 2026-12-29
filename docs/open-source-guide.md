# Using AgentForge for Open Source: Step by Step

## The idea
There are two separate folders:

| Folder | What it is |
|---|---|
| `Downloads\agentforge-python` | Your **tool** (the agent) |
| `Downloads\Spoon-Knife` | The **project you want to change** |

You stand inside the project folder and call the agent from the tool folder. The agent then works on the project.

We practise on `octocat/Spoon-Knife`, GitHub's repository for learning to fork. Practice pull requests there are not expected to be merged.

## Step 1: Fork (in the browser)
A fork is your own copy on GitHub.
1. Open https://github.com/octocat/Spoon-Knife
2. Click **Fork**, then **Create fork**.

## Step 2: Clone (download your fork)
Open a new PowerShell window:
```powershell
cd C:\Users\Lenovo\Downloads
git clone https://github.com/shdbfrz/Spoon-Knife.git
cd Spoon-Knife
```
Your prompt should now end with `Spoon-Knife>`.

## Step 3: Create a branch
A branch keeps your change separate from the main code.
```powershell
git switch -c practice-change
```

## Step 4: Start the agent in this folder
```powershell
C:\Users\Lenovo\Downloads\agentforge-python\.venv\Scripts\agentforge.exe
```
Choose `1` (CLI). The mode menu appears:
```text
1. agent   2. plan   3. ask   4. exit
```

## Step 5: Understand the project (ask)
Choose `3` and type:
```text
Read README.md and explain what this project is.
```
When it asks to save the answer, press **Enter**.

## Step 6: Plan (optional)
Choose `2` and type:
```text
Add a file named hello.py that prints my name, Shadab.
```
It shows numbered steps. Type `1` or `all`.

## Step 7: Make the change (agent)
If you skipped Step 6, choose `1` and type the same goal. You will see a diff:
- Lines starting with `+` are added.
- Lines starting with `-` are removed.

Type `y` to save, or press **Enter** to reject. Then choose `4` to exit.

## Step 8: Check your work
```powershell
git status
python hello.py
```
`git status` should list only the files you meant to change. For real projects, also run the tests described in `CONTRIBUTING.md`.

## Step 9: Commit and push
```powershell
git add hello.py
git commit -m "Add hello script"
git push -u origin practice-change
```

## Step 10: Open a pull request
A pull request asks the owner to take your change.
1. Open your fork on GitHub.
2. Click **Compare & pull request**.
3. Write what you changed and how you checked it.

For practice you can stop before clicking **Create pull request**.

## For a real project
1. Pick an issue labelled **good first issue**.
2. Read `CONTRIBUTING.md`, including any rule about AI tools.
3. Comment on the issue before starting.
4. In Step 5 and Step 7, paste the issue text.
5. Do not let the agent edit files longer than 20,000 characters. It may delete content.

## Common problems

| Problem | Fix |
|---|---|
| `agentforge.exe` not found | Check the folder path |
| `git push` says 403 | You cloned the original repository, not your fork |
| `Set OPENROUTER_API_KEY...` | Check `.env` in `agentforge-python` |
| File appeared in the wrong folder | Run `cd` into the project before starting the agent |
| `python` not found | Use `py hello.py` |