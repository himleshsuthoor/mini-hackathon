
import streamlit as st
from datetime import date
import tasks

SUBJECTS = ["Machine Learning", "Database Systems", "Calculus", "Other"]
PRIORITIES = ["High", "Medium", "Low"]


def plain(text):
    for ch in ["\\", "*", "_", "~", "`", "$", "[", "]"]:
        text = text.replace(ch, "\\" + ch)
    return text


def get_deadline(task):
    deadline = task["deadline"]

    if isinstance(deadline, date):
        return deadline

    return date.fromisoformat(str(deadline))


def get_priority_label(priority):
    if priority == "High":
        return ":red[**HIGH**]"
    elif priority == "Medium":
        return ":orange[**MEDIUM**]"
    else:
        return ":green[**LOW**]"


# Page configuration
st.set_page_config(
    page_title="StudyBuddy",
    page_icon="📚",
    layout="wide"
)


# Custom dashboard styling
st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    [data-testid="stSidebar"] {
        background-color: #172554;
    }

    [data-testid="stSidebar"] * {
        color: white;
    }

    .dashboard-subtitle {
        color: #64748b;
        font-size: 16px;
        margin-bottom: 25px;
    }

    div[data-testid="stMetric"] {
        background-color: #f1f5f9;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }

    div[data-testid="stMetric"] label {
        color: #475569;
    }

    div[data-testid="stMetricValue"] {
        color: #172554;
    }
</style>
""", unsafe_allow_html=True)


# Sidebar navigation
st.sidebar.title("📚 StudyBuddy")
st.sidebar.caption("Student Productivity Dashboard")

selected_page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "My Tasks"]
)

st.sidebar.divider()
st.sidebar.caption("Organize your studies. Stay productive.")


# Session state for editing
if "editing_task_id" not in st.session_state:
    st.session_state.editing_task_id = None


# Load task data
all_tasks = tasks.load_tasks()
summary = tasks.progress_summary()

today = date.today()


# Task calculations
overdue_tasks = [
    task for task in all_tasks
    if not task["done"] and get_deadline(task) < today
]

upcoming_tasks = [
    task for task in all_tasks
    if not task["done"]
    and 0 <= (get_deadline(task) - today).days <= 3
]

upcoming_tasks.sort(key=get_deadline)

recent_tasks = sorted(
    all_tasks,
    key=lambda task: task["id"],
    reverse=True
)[:5]


# DASHBOARD PAGE
if selected_page == "Dashboard":

    st.title("Welcome back, Student! 👋")

    st.markdown(
        '<p class="dashboard-subtitle">'
        'Here is an overview of your study progress.'
        '</p>',
        unsafe_allow_html=True
    )

    # Statistics cards
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Tasks", summary["total"])
    col2.metric("Completed", summary["done"])
    col3.metric("Pending", summary["pending"])
    col4.metric("Overdue", len(overdue_tasks))

    st.divider()

    # Overall progress
    st.subheader("Overall Progress")

    st.progress(summary["percent"] / 100)

    st.write(
        f"**{summary['percent']}%** completed — "
        f"{summary['done']} out of {summary['total']} tasks"
    )

    st.divider()

    # Upcoming deadlines and recent tasks
    left_col, right_col = st.columns(2)

    with left_col:

        st.subheader("📅 Upcoming Deadlines")
        st.caption("Tasks due within the next 3 days")

        if upcoming_tasks:

            for task in upcoming_tasks:

                deadline = get_deadline(task)

                st.markdown(
                    f"**{plain(task['title'])}**"
                    f" — {task['subject']}"
                )

                if deadline == today:
                    st.warning("Due today!")

                else:
                    days_left = (deadline - today).days
                    st.info(f"Due in {days_left} day(s)")

                st.divider()

        else:
            st.success("No upcoming deadlines!")

    with right_col:

        st.subheader("📝 Recent Tasks")
        st.caption("Your latest added tasks")

        if recent_tasks:

            for task in recent_tasks:

                if task["done"]:
                    status = "Completed"
                else:
                    status = "Pending"

                st.markdown(
                    f"**{plain(task['title'])}**"
                    f" — {task['subject']}"
                )

                st.caption(
                    f"{status} | {task['priority']} Priority"
                )

                st.divider()

        else:
            st.info("No tasks available. Add your first task!")

    # Overdue section
    if overdue_tasks:

        st.subheader("⚠️ Overdue Tasks")

        for task in overdue_tasks:

            st.error(
                f"{plain(task['title'])} — "
                f"Deadline: {task['deadline']}"
            )


# MY TASKS PAGE
elif selected_page == "My Tasks":

    st.title("My Tasks")
    st.caption("Create, search and manage your study tasks.")

    # ADD TASK
    st.subheader("Add a New Task")

    with st.form("add_task_form", clear_on_submit=True):

        title = st.text_input("Task Title")

        subject = st.selectbox(
            "Subject",
            SUBJECTS
        )

        deadline = st.date_input(
            "Deadline",
            value=today
        )

        priority = st.selectbox(
            "Priority",
            PRIORITIES
        )

        submitted = st.form_submit_button("Add Task")

    if submitted:

        if title.strip() == "":
            st.error("Please enter a task title.")

        else:

            tasks.add_task(
                title.strip(),
                subject,
                deadline,
                priority
            )

            st.success("Task added successfully!")

            if deadline < today:
                st.warning("This task has an overdue deadline!")

            st.rerun()

    st.divider()

    # SUBJECT FILTER AND SEARCH
    st.subheader("Your Task List")

    filter_col, search_col = st.columns(2)

    with filter_col:

        selected_subject = st.selectbox(
            "Filter by Subject",
            ["All"] + SUBJECTS
        )

    with search_col:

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

    # EDIT TASK FORM
    if st.session_state.editing_task_id is not None:

        edit_task = next(
            (
                task for task in all_tasks
                if task["id"] == st.session_state.editing_task_id
            ),
            None
        )

        if edit_task:

            st.divider()
            st.subheader("✏️ Edit Task")

            with st.form("edit_task_form"):

                edit_title = st.text_input(
                    "Task Title",
                    value=edit_task["title"]
                )

                edit_subject = st.selectbox(
                    "Subject",
                    SUBJECTS,
                    index=(
                        SUBJECTS.index(edit_task["subject"])
                        if edit_task["subject"] in SUBJECTS
                        else 0
                    )
                )

                edit_deadline = st.date_input(
                    "Deadline",
                    value=get_deadline(edit_task)
                )

                edit_priority = st.selectbox(
                    "Priority",
                    PRIORITIES,
                    index=PRIORITIES.index(edit_task["priority"])
                )

                update_button = st.form_submit_button("Update Task")

                cancel_button = st.form_submit_button("Cancel")

            if update_button:

                if edit_title.strip() == "":
                    st.error("Task title cannot be empty.")

                else:

                    updated_tasks = tasks.load_tasks()

                    for task in updated_tasks:

                        if task["id"] == st.session_state.editing_task_id:

                            task["title"] = edit_title.strip()
                            task["subject"] = edit_subject
                            task["deadline"] = str(edit_deadline)
                            task["priority"] = edit_priority

                            break

                    tasks.save_tasks(updated_tasks)

                    st.session_state.editing_task_id = None

                    st.success("Task updated successfully!")
                    st.rerun()

            if cancel_button:

                st.session_state.editing_task_id = None
                st.rerun()

        else:

            st.session_state.editing_task_id = None
            st.warning("Selected task was not found.")


    # DISPLAY TASKS
    if len(task_list) == 0:

        st.info("No matching tasks found.")

    for task in task_list:

        col1, col2, col3, col4 = st.columns([5, 1, 1, 1])

        task_deadline = get_deadline(task)

        is_overdue = (
            not task["done"]
            and task_deadline < today
        )

        priority_label = get_priority_label(
            task["priority"]
        )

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
                f"{priority_label}: "
                f"{plain(task['title'])} "
                f"({task['subject']}, due {task['deadline']})"
            )

        # Mark task as done
        if not task["done"]:

            if col2.button(
                "Done",
                key=f"done_{task['id']}"
            ):

                tasks.mark_done(task["id"])
                st.rerun()

        # Delete task
        if col3.button(
            "Delete",
            key=f"delete_{task['id']}"
        ):

            tasks.delete_task(task["id"])

            if st.session_state.editing_task_id == task["id"]:
                st.session_state.editing_task_id = None

            st.rerun()

        # Edit task
        if col4.button(
            "Edit",
            key=f"edit_{task['id']}"
        ):

            st.session_state.editing_task_id = task["id"]
            st.rerun()
