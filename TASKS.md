# Simple Task Manager

This repository now includes a small command-line script to keep track of tasks.
The script stores tasks in `tasks.json` in the repository root.

## Usage

Run the script with Python 3:

```bash
python3 task_manager.py add "My task description"
python3 task_manager.py list
python3 task_manager.py done 1
python3 task_manager.py remove 1
```

Each task is assigned a number. Use `list` to display tasks, `add` to add a new
task, `done` to mark a task complete, and `remove` to delete a task.
