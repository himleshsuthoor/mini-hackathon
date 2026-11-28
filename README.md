# StudyBuddy - Student Task Manager

Live demo: https://mini-hackathon-studdybuddy.streamlit.app/

## Problem

University students manage assignments, lab tasks, quizzes, exams and personal study goals across several subjects at the same time. Most of them keep track in chat messages, notebooks or memory, so deadlines get missed and it is unclear what to work on first. This leads to last-minute work and avoidable loss of marks.

## Solution and features

StudyBuddy is a simple web app where a student adds academic tasks with a subject, deadline and priority, sees them automatically sorted by what matters most, and tracks progress as tasks get completed.

1. Add a task with title, subject, deadline and priority.
2. View tasks sorted by priority and then deadline, with a subject filter.
3. Mark tasks as done or delete them, and see a progress summary.

## Team and roles

* Himlesh Suthoor - Product lead (A)
* Wajood Ali - Front end (B)
* Usman Asad - Logic (C)

## What we would build next

Deadline reminders, user accounts with login, a calendar view, overdue highlighting, per-user storage.

## Tech stack
Python 3, Streamlit for the interface, a JSON file (tasks.json) for storage, pytest for tests. Deployed on Streamlit Community Cloud.

## How to run locally
```bash
git clone  https://github.com/himleshsuthoor/mini-hackathon.git
cd mini-hackathon
pip install -r requirements.txt
streamlit run app.py
```

## AI Log
| Tool | What we used it for | What it got wrong / what we fixed |
| --- | --- | --- |
| Gemini | Writing `tasks.py` storage, sorting, task update, and progress summary functions | `load_tasks()` only checked if `tasks.json` existed, causing a `JSONDecodeError` crash when the file was empty or invalid; we wrapped `json.load()` in `try`/`except json.JSONDecodeError` to return `[]` safely |
| ChatGPT | Building the Streamlit form, task list, subject filter, and Done/Delete buttons in `app.py` | `col1.write()` rendered task titles as Markdown, turning inputs like `*Read chapter 5*` into italics and hiding the asterisks; we added a `plain()` helper to escape Markdown characters so titles display literally |
