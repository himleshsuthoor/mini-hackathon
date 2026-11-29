
import streamlit as st
from datetime import date
import tasks

SUBJECTS = ["Machine Learning", "Database Systems", "Calculus", "Other"]

def plain(text):
    for ch in ["\\", "*", "_", "~", "`", "$", "[", "]"]:
        text = text.replace(ch, "\\" + ch)
    return text

st.set_page_config(page_title="StudyBuddy", page_icon="📚")
st.title("StudyBuddy - Student Task Manager")

st.subheader("Add a new task")

with st.form("add_task_form", clear_on_submit=True):
    title = st.text_input("Task title")
    subject = st.selectbox("Subject", SUBJECTS)
    deadline = st.date_input("Deadline", value=date.today())
    priority = st.selectbox("Priority", ["High", "Medium", "Low"])
    submitted = st.form_submit_button("Add task")

if submitted:
    if title.strip() == "":
        st.error("Please enter a task title.")
    else:
        tasks.add_task(title.strip(), subject, deadline, priority)
        st.success("Task added.")

        if deadline < date.today():
            st.warning("This task has an overdue deadline!")

st.subheader("Your tasks")

summary = tasks.progress_summary()
st.progress(summary["percent"] / 100)
st.write(f"{summary['done']} of {summary['total']} tasks completed ({summary['percent']}%)")

selected_subject = st.selectbox("Filter by subject", ["All"] + SUBJECTS)

search_query = st.text_input(
    "Search Tasks",
    placeholder="Search by task title..."
)

task_list = tasks.get_sorted_tasks(selected_subject)

query = search_query.strip().lower()

if query:
    task_list = [
        task for task in task_list
        if query in task["title"].lower()
    ]

if len(task_list) == 0:
    st.info("No tasks yet. Add your first task above.")

for task in task_list:
    col1, col2, col3 = st.columns([6, 1, 1])

    task_deadline = task["deadline"]

    if isinstance(task_deadline, str):
        task_deadline = date.fromisoformat(task_deadline)

    is_overdue = not task["done"] and task_deadline < date.today()

    if task["priority"] == "High":
        priority_label = ":red[**HIGH**]"
    elif task["priority"] == "Medium":
        priority_label = ":blue[**MEDIUM**]"
    else:
        priority_label = ":green[**LOW**]"

    if task["done"]:
        col1.write(
            f"~~{plain(task['title'])}~~ "
            f"({task['subject']}, due {task['deadline']})"
        )
    elif is_overdue:
        col1.markdown(
            f"⚠️ **OVERDUE** - {priority_label}: "
            f"{plain(task['title'])} "
            f"({task['subject']}, due {task['deadline']})"
        )
    else:
        col1.markdown(
            f"{priority_label}: {plain(task['title'])} "
            f"({task['subject']}, due {task['deadline']})"
        )

    if not task["done"]:
        if col2.button("Done", key=f"done_{task['id']}"):
            tasks.mark_done(task["id"])
            st.rerun()

    if col3.button("Delete", key=f"delete_{task['id']}"):
        tasks.delete_task(task["id"])
        st.rerun()
