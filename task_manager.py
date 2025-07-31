import json
import os
import sys

TASK_FILE = 'tasks.json'

def load_tasks():
    if os.path.exists(TASK_FILE):
        with open(TASK_FILE, 'r') as f:
            return json.load(f)
    return []

def save_tasks(tasks):
    with open(TASK_FILE, 'w') as f:
        json.dump(tasks, f, indent=2)

def list_tasks():
    tasks = load_tasks()
    if not tasks:
        print('No tasks found.')
        return
    for i, t in enumerate(tasks, 1):
        status = '✓' if t.get('done') else ' '
        print(f'{i}. [{status}] {t.get("desc", "")}')

def add_task(desc):
    tasks = load_tasks()
    tasks.append({'desc': desc, 'done': False})
    save_tasks(tasks)
    print('Task added.')

def complete_task(index):
    tasks = load_tasks()
    if 0 < index <= len(tasks):
        tasks[index-1]['done'] = True
        save_tasks(tasks)
        print('Task marked complete.')
    else:
        print('Invalid task number')

def remove_task(index):
    tasks = load_tasks()
    if 0 < index <= len(tasks):
        tasks.pop(index-1)
        save_tasks(tasks)
        print('Task removed.')
    else:
        print('Invalid task number')

def usage():
    print('Usage: task_manager.py [add|list|done|remove] [args]')

if __name__ == '__main__':
    if len(sys.argv) < 2:
        usage()
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == 'add' and len(sys.argv) > 2:
        add_task(' '.join(sys.argv[2:]))
    elif cmd == 'list':
        list_tasks()
    elif cmd == 'done' and len(sys.argv) > 2:
        complete_task(int(sys.argv[2]))
    elif cmd == 'remove' and len(sys.argv) > 2:
        remove_task(int(sys.argv[2]))
    else:
        usage()
