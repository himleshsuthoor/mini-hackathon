
import streamlit as st
from datetime import date
from html import escape
import tasks

SUBJECTS = [
    "Machine Learning",
    "Database Systems",
    "Calculus",
    "Other"
]

PRIORITIES = ["High", "Medium", "Low"]


# Helper functions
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


# Custom CSS
st.markdown("""
<style>

    .stApp {
        background: #f5f6fc;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1400px;
    }

    /* Sidebar */

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #111827,
            #312e81
        );
    }

    [data-testid="stSidebar"] * {
        color: white;
    }

    /* Welcome Banner */

    .hero {
        background: linear-gradient(
            120deg,
            #172554,
            #4338ca,
            #7c3aed
        );
        padding: 35px;
        border-radius: 22px;
        color: white;
        margin-bottom: 25px;
        box-shadow: 0 8px 25px rgba(49, 46, 129, 0.18);
    }

    .hero h1 {
        color: white;
        font-size: 34px;
        margin-bottom: 8px;
    }

    .hero p {
        color: #e0e7ff;
        font-size: 16px;
        margin-bottom: 0;
    }

    /* Statistics Cards */

    div[data-testid="stMetric"] {
        background: white;
        padding: 22px;
        border-radius: 16px;
        border: 1px solid #e5e7eb;
        box-shadow: 0 4px 15px rgba(31, 41, 55, 0.05);
    }

    div[data-testid="stMetricValue"] {
        color: #312e81;
        font-weight: 700;
    }

    div[data-testid="stMetricLabel"] {
        color: #64748b;
    }

    /* Section Headings */

    h2, h3 {
        color: #1e293b;
    }

    /* Task Cards */

    .task-card {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 14px;
        padding: 16px;
        margin-bottom: 12px;
        box-shadow: 0 3px 12px rgba(15, 23, 42, 0.04);
    }

    .task-title {
        color: #1e293b;
        font-weight: 700;
        font-size: 16px;
        margin-bottom: 5px;
    }

    .task-info {
        color: #64748b;
        font-size: 13px;
    }

    /* Buttons */

    div.stButton > button {
        border-radius: 10px;
        font-weight: 600;
        border: 1px solid #c7d2fe;
    }

    div.stButton > button:hover {
        border-color: #6366f1;
        color: #4338ca;
    }

    /* Forms */

    [data-testid="stForm"] {
        background: white;
        padding: 20px;
        border-radius: 16px;
        border: 1px solid #e5e7eb;
    }

</style>
""", unsafe_allow_html=True)


# Sidebar Navigation
st.sidebar.title("📚 StudyBuddy")
st.sidebar.caption("Student Productivity Dashboard")

selected_page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "My Tasks"]
)

st.sidebar.divider()

st.sidebar.caption(
    "Organize your studies. Stay productive."
)


# Session State
if "editing_task_id" not in st.session_state:
    st.session_state.editing_task_id = None


# Load Task Data
all_tasks = tasks.load_tasks()

summary = tasks.progress_summary()

today = date.today()


# Task Calculations
overdue_tasks = [
    task for task in all_tasks
    if not task["done"]
    and get_deadline(task) < today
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


# ==================================
# DASHBOARD PAGE
# ==================================

if selected_page == "Dashboard":

    # Welcome Banner
    st.markdown("""
    <div class="hero">
        <h1>Welcome Back, Student! 👋</h1>
        <p>
        Your personal study space. Plan smarter,
        stay organized and achieve your academic goals.
        </p>
    </div>
    """, unsafe_allow_html=True)


    # Statistics
    st.subheader("📊 Your Study Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "📚 Total Tasks",
        summary["total"]
    )

    col2.metric(
        "✅ Completed",
        summary["done"]
    )

    col3.metric(
        "⏳ Pending",
        summary["pending"]
    )

    col4.metric(
        "⚠️ Overdue",
        len(overdue_tasks)
    )


    st.write("")


    # Overall Progress
    st.subheader("🎯 Your Overall Progress")

    progress_col, message_col = st.columns([2, 1])

    with progress_col:

        st.progress(
            summary["percent"] / 100
        )

        st.markdown(
            f"**{summary['percent']}% completed**"
        )

        st.caption(
            f"{summary['done']} out of "
            f"{summary['total']} tasks completed"
        )

    with message_col:

        if summary["percent"] == 100 and summary["total"] > 0:

            st.success(
                "Amazing! All tasks completed."
            )

        elif summary["percent"] >= 50:

            st.info(
                "Great progress! Keep going."
            )

        else:

            st.info(
                "Every completed task counts!"
            )


    st.divider()


    # Upcoming Deadlines and Recent Tasks
    left_col, right_col = st.columns(2)


    # Upcoming Deadlines
    with left_col:

        st.subheader("📅 Upcoming Deadlines")

        st.caption(
            "Your tasks due within the next 3 days"
        )

        if upcoming_tasks:

            for task in upcoming_tasks:

                deadline = get_deadline(task)

                safe_title = escape(task["title"])
                safe_subject = escape(task["subject"])

                st.markdown(
                    f"""
                    <div class="task-card">
                        <div class="task-title">
                            {safe_title}
                        </div>
                        <div class="task-info">
                            {safe_subject} |
                            {task['priority']} Priority |
                            {deadline}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if deadline == today:

                    st.warning("Due today!")

                else:

                    days_left = (
                        deadline - today
                    ).days

                    st.caption(
                        f"{days_left} day(s) remaining"
                    )

        else:

            st.success(
                "No upcoming deadlines. You're all clear!"
            )


    # Recent Tasks
    with right_col:

        st.subheader("📝 Recent Tasks")

        st.caption(
            "Your latest added tasks"
        )

        if recent_tasks:

            for task in recent_tasks:

                if task["done"]:
                    status = "Completed"
                else:
                    status = "Pending"

                safe_title = escape(task["title"])
                safe_subject = escape(task["subject"])

                st.markdown(
                    f"""
                    <div class="task-card">
                        <div class="task-title">
                            {safe_title}
                        </div>
                        <div class="task-info">
                            {safe_subject} |
                            {task['priority']} Priority |
                            {status}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:

            st.info(
                "No tasks yet. Start by adding your first task!"
            )


    # Overdue Tasks
    if overdue_tasks:

        st.divider()

        st.subheader("🚨 Needs Your Attention")

        for task in overdue_tasks:

            st.error(
                f"**{plain(task['title'])}** — "
                f"Deadline: {task['deadline']}"
            )


    # Dashboard Footer
    st.divider()

    st.caption(
        "StudyBuddy | Stay Focused. "
        "Stay Organized. Keep Learning."
    )


# ==================================
# MY TASKS PAGE
# ==================================

elif selected_page == "My Tasks":

    st.title("My Tasks")

    st.caption(
        "Create, search and manage your study tasks."
    )


    # ADD TASK
    st.subheader("➕ Add a New Task")

    with st.form(
        "add_task_form",
        clear_on_submit=True
    ):

        title = st.text_input(
            "Task Title"
        )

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

        submitted = st.form_submit_button(
            "Add Task"
        )


    if submitted:

        if title.strip() == "":

            st.error(
                "Please enter a task title."
            )

        else:

            tasks.add_task(
                title.strip(),
                subject,
                deadline,
                priority
            )

            st.success(
                "Task added successfully!"
            )

            if deadline < today:

                st.warning(
                    "This task has an overdue deadline!"
                )

            st.rerun()


    st.divider()


    # SEARCH AND FILTER
    st.subheader("📋 Your Task List")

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


    task_list = tasks.get_sorted_tasks(
        selected_subject
    )

    query = search_query.strip().lower()

    if query:

        task_list = [
            task for task in task_list
            if query in task["title"].lower()
        ]


    # ==================================
    # EDIT TASK FORM
    # ==================================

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
                    index=(
                        PRIORITIES.index(edit_task["priority"])
                        if edit_task["priority"] in PRIORITIES
                        else 0
                    )
                )

                update_button = st.form_submit_button(
                    "Update Task"
                )

                cancel_button = st.form_submit_button(
                    "Cancel"
                )


            if update_button:

                if edit_title.strip() == "":

                    st.error(
                        "Task title cannot be empty."
                    )

                else:

                    updated_tasks = tasks.load_tasks()

                    for task in updated_tasks:

                        if task["id"] == st.session_state.editing_task_id:

                            task["title"] = edit_title.strip()

                            task["subject"] = edit_subject

                            task["deadline"] = str(edit_deadline)

                            task["priority"] = edit_priority

                            break


                    tasks.save_tasks(
                        updated_tasks
                    )

                    st.session_state.editing_task_id = None

                    st.success(
                        "Task updated successfully!"
                    )

                    st.rerun()


            if cancel_button:

                st.session_state.editing_task_id = None

                st.rerun()

        else:

            st.session_state.editing_task_id = None

            st.warning(
                "Selected task was not found."
            )


    # ==================================
    # DISPLAY TASKS
    # ==================================

    if len(task_list) == 0:

        st.info(
            "No matching tasks found."
        )


    for task in task_list:

        col1, col2, col3, col4 = st.columns(
            [5, 1, 1, 1]
        )

        task_deadline = get_deadline(task)

        is_overdue = (
            not task["done"]
            and task_deadline < today
        )

        priority_label = get_priority_label(
            task["priority"]
        )


        # Task Information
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


        # Mark Task as Done
        if not task["done"]:

            if col2.button(
                "Done",
                key=f"done_{task['id']}"
            ):

                tasks.mark_done(
                    task["id"]
                )

                st.rerun()


        # Delete Task
        if col3.button(
            "Delete",
            key=f"delete_{task['id']}"
        ):

            tasks.delete_task(
                task["id"]
            )

            if st.session_state.editing_task_id == task["id"]:

                st.session_state.editing_task_id = None

            st.rerun()


        # Edit Task
        if col4.button(
            "Edit",
            key=f"edit_{task['id']}"
        ):

            st.session_state.editing_task_id = task["id"]

            st.rerun()
