
import streamlit as st
import pandas as pd
import calendar
import csv
import io

from datetime import date, timedelta
from html import escape

import tasks


# ==================================
# CONSTANTS
# ==================================

SUBJECTS = [
    "Machine Learning",
    "Operating Systems",
    "Compiler Construction",
    "Database Systems",
    "Web Engineering",
    "Calculus",
    "Other"
]

PRIORITIES = ["High", "Medium", "Low"]

STATUS_OPTIONS = [
    "All",
    "Pending",
    "Completed",
    "Overdue"
]


# ==================================
# HELPER FUNCTIONS
# ==================================

def plain(text):
    for ch in ["\\", "*", "_", "~", "`", "$", "[", "]"]:
        text = str(text).replace(ch, "\\" + ch)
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
    return ":green[**LOW**]"


def get_task_status(task, today):
    if task["done"]:
        return "Completed"

    if get_deadline(task) < today:
        return "Overdue"

    return "Pending"


def get_tasks_for_date(task_list, selected_date):
    return [
        task for task in task_list
        if get_deadline(task) == selected_date
    ]


def create_csv(task_list):
    output = io.StringIO()

    fieldnames = [
        "ID",
        "Title",
        "Subject",
        "Deadline",
        "Priority",
        "Status"
    ]

    writer = csv.DictWriter(
        output,
        fieldnames=fieldnames
    )

    writer.writeheader()

    for task in task_list:
        writer.writerow({
            "ID": task["id"],
            "Title": task["title"],
            "Subject": task["subject"],
            "Deadline": task["deadline"],
            "Priority": task["priority"],
            "Status": get_task_status(task, date.today())
        })

    return output.getvalue()


def make_chart_data(all_tasks):
    today = date.today()
    days = []

    for i in range(7):
        current_day = today + timedelta(days=i)

        completed = sum(
            1 for task in all_tasks
            if get_deadline(task) == current_day and task["done"]
        )

        pending = sum(
            1 for task in all_tasks
            if get_deadline(task) == current_day and not task["done"]
        )

        days.append({
            "Day": current_day.strftime("%a"),
            "Completed": completed,
            "Pending": pending
        })

    return pd.DataFrame(days)


# ==================================
# PAGE CONFIGURATION
# ==================================

st.set_page_config(
    page_title="StudyBuddy",
    page_icon="📚",
    layout="wide"
)


# ==================================
# DARK NEON CSS
# ==================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

* {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(circle at 10% 10%, #172554 0%, transparent 30%),
        radial-gradient(circle at 90% 80%, #3b0764 0%, transparent 30%),
        linear-gradient(135deg, #020617, #0f172a, #111827);

    background-size: 200% 200%;
    animation: backgroundMove 15s ease infinite;
    color: #e2e8f0;
}

@keyframes backgroundMove {
    0% { background-position: 0% 0%; }
    50% { background-position: 100% 100%; }
    100% { background-position: 0% 0%; }
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
    animation: pageEnter 0.7s ease;
}

@keyframes pageEnter {
    from {
        opacity: 0;
        transform: translateY(15px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(
        160deg,
        #020617,
        #172554,
        #3b0764
    );
    background-size: 200% 200%;
    animation: sidebarGlow 10s ease infinite;
    border-right: 1px solid rgba(139, 92, 246, 0.3);
}

@keyframes sidebarGlow {
    0% { background-position: 0% 0%; }
    50% { background-position: 100% 100%; }
    100% { background-position: 0% 0%; }
}

[data-testid="stSidebar"] * {
    color: #f8fafc;
}

[data-testid="stSidebar"] h1 {
    font-weight: 800;
    color: #c4b5fd;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 10px;
    border-radius: 12px;
    transition: all 0.3s ease;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(139, 92, 246, 0.25);
    transform: translateX(5px);
}

/* HEADINGS */

h1, h2, h3 {
    color: #e9d5ff !important;
    font-weight: 800 !important;
}

p, label, span {
    color: #cbd5e1;
}

/* HERO */

.hero {
    position: relative;
    overflow: hidden;
    padding: 42px;
    border-radius: 25px;
    margin-bottom: 30px;

    background: linear-gradient(
        120deg,
        #1e1b4b,
        #4c1d95,
        #1d4ed8,
        #7e22ce
    );

    background-size: 300% 300%;

    animation:
        heroGradient 8s ease infinite,
        heroEnter 0.9s ease;

    border: 1px solid rgba(196, 181, 253, 0.3);

    box-shadow:
        0 15px 45px rgba(124, 58, 237, 0.25),
        inset 0 0 30px rgba(255,255,255,0.04);
}

@keyframes heroGradient {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes heroEnter {
    from {
        opacity: 0;
        transform: translateY(-20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.hero::before {
    content: "";
    position: absolute;
    width: 260px;
    height: 260px;
    border-radius: 50%;
    background: rgba(255,255,255,0.08);
    right: -50px;
    top: -100px;
    animation: floatBubble 7s ease-in-out infinite;
}

.hero::after {
    content: "";
    position: absolute;
    width: 150px;
    height: 150px;
    border-radius: 50%;
    background: rgba(255,255,255,0.08);
    right: 180px;
    bottom: -100px;
    animation: floatBubble 9s ease-in-out infinite reverse;
}

@keyframes floatBubble {
    0%, 100% {
        transform: translateY(0) translateX(0);
    }
    50% {
        transform: translateY(-25px) translateX(15px);
    }
}

.hero h1 {
    position: relative;
    z-index: 1;
    color: white !important;
    font-size: 36px;
    font-weight: 800;
    margin-bottom: 10px;
}

.hero p {
    position: relative;
    z-index: 1;
    color: #ddd6fe;
    font-size: 16px;
    line-height: 1.7;
}

/* METRIC CARDS */

div[data-testid="stMetric"] {
    background: linear-gradient(
        145deg,
        rgba(30, 41, 59, 0.95),
        rgba(49, 46, 129, 0.55)
    );

    padding: 22px;
    border-radius: 20px;
    border: 1px solid rgba(139, 92, 246, 0.35);

    box-shadow: 0 8px 25px rgba(0,0,0,0.25);

    transition: all 0.35s ease;
    animation: cardEnter 0.8s ease both;
    backdrop-filter: blur(12px);
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-8px) scale(1.02);
    border-color: #a78bfa;
    box-shadow: 0 15px 35px rgba(124,58,237,0.25);
}

@keyframes cardEnter {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

div[data-testid="stMetricValue"] {
    color: #c4b5fd;
    font-weight: 800;
}

div[data-testid="stMetricLabel"] {
    color: #cbd5e1;
    font-weight: 600;
}

/* TASK CARDS */

.task-card {
    position: relative;
    overflow: hidden;

    background: rgba(30, 41, 59, 0.85);
    border: 1px solid rgba(99, 102, 241, 0.3);
    border-left: 4px solid #8b5cf6;

    border-radius: 16px;
    padding: 18px;
    margin-bottom: 14px;

    box-shadow: 0 5px 18px rgba(0,0,0,0.2);

    transition: all 0.3s ease;
    animation: taskEnter 0.6s ease both;
}

.task-card:hover {
    transform: translateX(7px);
    border-left-color: #22d3ee;
    box-shadow: 0 10px 25px rgba(99,102,241,0.2);
}

@keyframes taskEnter {
    from {
        opacity: 0;
        transform: translateY(12px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.task-title {
    color: #f1f5f9;
    font-weight: 700;
    font-size: 16px;
    margin-bottom: 7px;
}

.task-info {
    color: #94a3b8;
    font-size: 13px;
}

/* BUTTONS */

div.stButton > button,
div.stDownloadButton > button {
    border-radius: 12px;
    font-weight: 700;

    background: linear-gradient(
        120deg,
        #4338ca,
        #7c3aed
    );

    color: white;
    border: 1px solid #8b5cf6;
    transition: all 0.25s ease;
}

div.stButton > button:hover,
div.stDownloadButton > button:hover {
    border-color: #22d3ee;
    color: white;
    transform: translateY(-3px);
    box-shadow: 0 6px 18px rgba(99,102,241,0.35);
}

/* INPUTS */

input, textarea {
    background-color: #1e293b !important;
    color: white !important;
}

[data-baseweb="select"] > div {
    background-color: #1e293b !important;
    border-color: #6366f1 !important;
}

[data-testid="stForm"] {
    background: rgba(30, 41, 59, 0.85);
    padding: 22px;
    border-radius: 18px;
    border: 1px solid rgba(139,92,246,0.3);
    box-shadow: 0 6px 20px rgba(0,0,0,0.2);
}

/* PROGRESS BAR */

[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(
        90deg,
        #4338ca,
        #7c3aed,
        #22d3ee
    );

    background-size: 200% 100%;
    animation: progressGlow 3s linear infinite;
    border-radius: 20px;
}

@keyframes progressGlow {
    from { background-position: 0% 0%; }
    to { background-position: 200% 0%; }
}

/* CHART CONTAINERS */

[data-testid="stVegaLiteChart"],
[data-testid="stArrowVegaLiteChart"],
[data-testid="stLineChart"],
[data-testid="stBarChart"] {
    background: rgba(30, 41, 59, 0.65);
    padding: 12px;
    border-radius: 18px;
    border: 1px solid rgba(139,92,246,0.25);
    transition: all 0.3s ease;
}

[data-testid="stVegaLiteChart"]:hover,
[data-testid="stLineChart"]:hover,
[data-testid="stBarChart"]:hover {
    border-color: #8b5cf6;
    box-shadow: 0 8px 25px rgba(124,58,237,0.15);
}

/* ALERTS */

[data-testid="stAlert"] {
    border-radius: 14px;
    animation: alertEnter 0.5s ease;
}

@keyframes alertEnter {
    from {
        opacity: 0;
        transform: translateX(-10px);
    }
    to {
        opacity: 1;
        transform: translateX(0);
    }
}

/* DIVIDERS */

hr {
    border-color: rgba(139,92,246,0.25);
}

/* ACCESSIBILITY */

@media (prefers-reduced-motion: reduce) {
    *,
    *::before,
    *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ==================================
# SIDEBAR NAVIGATION
# ==================================

st.sidebar.title("📚 StudyBuddy")
st.sidebar.caption("Student Productivity Dashboard")

selected_page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "My Tasks",
        "Calendar",
        "Analytics",
        "Weekly Planner"
    ]
)

st.sidebar.divider()

st.sidebar.caption(
    "Organize your studies. Stay productive."
)


# ==================================
# SESSION STATE
# ==================================

if "editing_task_id" not in st.session_state:
    st.session_state.editing_task_id = None

if "calendar_month" not in st.session_state:
    current_date = date.today()

    st.session_state.calendar_month = date(
        current_date.year,
        current_date.month,
        1
    )


# ==================================
# LOAD TASK DATA
# ==================================

all_tasks = tasks.load_tasks()

summary = tasks.progress_summary()

today = date.today()


# ==================================
# TASK CALCULATIONS
# ==================================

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

recent_tasks = all_tasks[-5:][::-1]

completed_tasks = [
    task for task in all_tasks
    if task["done"]
]

pending_tasks = [
    task for task in all_tasks
    if not task["done"]
]


# ==================================
# DASHBOARD PAGE
# ==================================

if selected_page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <h1>Welcome to StudyBuddy 👋</h1>
        <p>
            Your personal productivity space.
            Organize your tasks, track your progress
            and make every study session count.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("📊 Your Study Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("📚 Total Tasks", summary["total"])
    col2.metric("✅ Completed", summary["done"])
    col3.metric("⏳ Pending", summary["pending"])
    col4.metric("⚠️ Overdue", len(overdue_tasks))

    st.write("")

    # OVERALL PROGRESS

    st.subheader("🎯 Your Overall Progress")

    progress_col, message_col = st.columns([2, 1])

    with progress_col:

        st.progress(summary["percent"] / 100)

        st.markdown(
            f"**{summary['percent']}% completed**"
        )

        st.caption(
            f"{summary['done']} out of "
            f"{summary['total']} tasks completed"
        )

    with message_col:

        if summary["percent"] == 100 and summary["total"] > 0:
            st.success("Amazing! All tasks completed!")

        elif summary["percent"] >= 50:
            st.info("Great progress! Keep going.")

        else:
            st.info("Every completed task counts!")

    st.divider()

    # DASHBOARD GRAPHS

    st.subheader("📈 Your Study Insights")

    if all_tasks:

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:

            st.markdown("**Task Completion Overview**")

            donut_data = pd.DataFrame({
                "Status": ["Completed", "Pending"],
                "Tasks": [
                    len(completed_tasks),
                    len(pending_tasks)
                ]
            })

            donut_spec = {
                "mark": {
                    "type": "arc",
                    "innerRadius": 75,
                    "outerRadius": 125,
                    "cornerRadius": 5
                },
                "encoding": {
                    "theta": {
                        "field": "Tasks",
                        "type": "quantitative"
                    },
                    "color": {
                        "field": "Status",
                        "type": "nominal",
                        "scale": {
                            "domain": ["Completed", "Pending"],
                            "range": ["#22d3ee", "#8b5cf6"]
                        },
                        "legend": {
                            "orient": "bottom",
                            "labelColor": "#e2e8f0",
                            "titleColor": "#e2e8f0"
                        }
                    },
                    "tooltip": [
                        {"field": "Status"},
                        {"field": "Tasks"}
                    ]
                },
                "view": {"stroke": None},
                "background": "transparent"
            }

            st.vega_lite_chart(
                donut_data,
                donut_spec,
                use_container_width=True
            )

        with chart_col2:

            st.markdown("**Subject-wise Task Distribution**")

            subject_data = []

            for subject_name in SUBJECTS:

                count = sum(
                    1 for task in all_tasks
                    if task["subject"] == subject_name
                )

                subject_data.append({
                    "Subject": subject_name,
                    "Tasks": count
                })

            subject_df = pd.DataFrame(subject_data)

            st.bar_chart(
                subject_df,
                x="Subject",
                y="Tasks",
                color="#8b5cf6"
            )

        st.markdown("**Weekly Deadline Overview**")

        weekly_df = make_chart_data(all_tasks)

        st.line_chart(
            weekly_df.set_index("Day"),
            color=["#22d3ee", "#a78bfa"]
        )

    else:
        st.info("Add tasks to see your study graphs.")

    st.divider()

    # DEADLINE REMINDERS

    st.subheader("🔔 Deadline Reminders")

    if overdue_tasks:

        st.error(
            f"You have {len(overdue_tasks)} overdue task(s). "
            "Please review them."
        )

    due_today = [
        task for task in all_tasks
        if not task["done"]
        and get_deadline(task) == today
    ]

    if due_today:

        for task in due_today:
            st.warning(
                f"Due today: {plain(task['title'])}"
            )

    if upcoming_tasks:

        st.info(
            f"You have {len(upcoming_tasks)} upcoming task(s) "
            "within the next 3 days."
        )

    if not overdue_tasks and not due_today and not upcoming_tasks:

        st.success(
            "No urgent deadlines. You are all caught up!"
        )

    st.divider()

    # UPCOMING AND RECENT TASKS

    left_col, right_col = st.columns(2)

    with left_col:

        st.subheader("📅 Upcoming Deadlines")
        st.caption("Tasks due within the next 3 days")

        if upcoming_tasks:

            for task in upcoming_tasks:

                deadline = get_deadline(task)

                st.markdown(
                    f"""
                    <div class="task-card">
                        <div class="task-title">
                            {escape(task['title'])}
                        </div>
                        <div class="task-info">
                            {escape(task['subject'])} |
                            {escape(task['priority'])} Priority |
                            {deadline}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if deadline == today:
                    st.warning("Due today!")
                else:
                    days_left = (deadline - today).days
                    st.caption(
                        f"{days_left} day(s) remaining"
                    )

        else:
            st.success("No upcoming deadlines!")

    with right_col:

        st.subheader("📝 Recent Tasks")
        st.caption("Your latest added tasks")

        if recent_tasks:

            for task in recent_tasks:

                status = (
                    "Completed" if task["done"]
                    else "Pending"
                )

                st.markdown(
                    f"""
                    <div class="task-card">
                        <div class="task-title">
                            {escape(task['title'])}
                        </div>
                        <div class="task-info">
                            {escape(task['subject'])} |
                            {escape(task['priority'])} Priority |
                            {status}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:
            st.info("Add your first task to get started!")

    # OVERDUE TASKS

    if overdue_tasks:

        st.divider()
        st.subheader("🚨 Needs Your Attention")

        for task in overdue_tasks:

            st.error(
                f"**{plain(task['title'])}** — "
                f"Deadline: {task['deadline']}"
            )

    st.divider()

    st.caption(
        "StudyBuddy | Stay Focused. Stay Organized. Keep Learning."
    )


# ==================================
# MY TASKS PAGE
# ==================================

elif selected_page == "My Tasks":

    st.title("📋 My Tasks")

    st.caption(
        "Create, search, filter and manage your study tasks."
    )

    # ADD TASK

    st.subheader("➕ Add a New Task")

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

    selected_status = st.selectbox(
        "Filter by Status",
        STATUS_OPTIONS
    )

    task_list = tasks.get_sorted_tasks(selected_subject)

    query = search_query.strip().lower()

    if query:

        task_list = [
            task for task in task_list
            if query in task["title"].lower()
        ]

    if selected_status != "All":

        task_list = [
            task for task in task_list
            if get_task_status(task, today) == selected_status
        ]

    # EXPORT TASKS

    st.download_button(
        label="⬇️ Export Tasks as CSV",
        data=create_csv(task_list),
        file_name="studybuddy_tasks.csv",
        mime="text/csv"
    )

    st.divider()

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

                update_button = st.form_submit_button("Update Task")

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

            if st.button("Cancel Editing"):
                st.session_state.editing_task_id = None
                st.rerun()

        else:

            st.session_state.editing_task_id = None
            st.warning("Selected task was not found.")

    # DISPLAY TASKS

    if not task_list:
        st.info("No matching tasks found.")

    for task in task_list:

        col1, col2, col3, col4 = st.columns([5, 1, 1, 1])

        task_deadline = get_deadline(task)

        is_overdue = (
            not task["done"]
            and task_deadline < today
        )

        priority_label = get_priority_label(task["priority"])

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

        # DONE BUTTON

        if not task["done"]:

            if col2.button(
                "Done",
                key=f"done_{task['id']}"
            ):

                tasks.mark_done(task["id"])
                st.rerun()

        # DELETE BUTTON

        if col3.button(
            "Delete",
            key=f"delete_{task['id']}"
        ):

            tasks.delete_task(task["id"])

            if st.session_state.editing_task_id == task["id"]:
                st.session_state.editing_task_id = None

            st.rerun()

        # EDIT BUTTON

        if col4.button(
            "Edit",
            key=f"edit_{task['id']}"
        ):

            st.session_state.editing_task_id = task["id"]
            st.rerun()


# ==================================
# CALENDAR PAGE
# ==================================

elif selected_page == "Calendar":

    st.title("📅 Study Calendar")

    st.caption(
        "View your tasks and deadlines month by month."
    )

    # MONTH NAVIGATION

    month_col1, month_col2, month_col3 = st.columns([1, 3, 1])

    with month_col1:

        if st.button("⬅ Previous Month"):

            current_month = st.session_state.calendar_month

            if current_month.month == 1:

                st.session_state.calendar_month = date(
                    current_month.year - 1,
                    12,
                    1
                )

            else:

                st.session_state.calendar_month = date(
                    current_month.year,
                    current_month.month - 1,
                    1
                )

            st.rerun()

    with month_col2:

        current_month = st.session_state.calendar_month

        st.markdown(
            f"<h3 style='text-align:center;'>"
            f"{current_month.strftime('%B %Y')}"
            f"</h3>",
            unsafe_allow_html=True
        )

    with month_col3:

        if st.button("Next Month ➡"):

            current_month = st.session_state.calendar_month

            if current_month.month == 12:

                st.session_state.calendar_month = date(
                    current_month.year + 1,
                    1,
                    1
                )

            else:

                st.session_state.calendar_month = date(
                    current_month.year,
                    current_month.month + 1,
                    1
                )

            st.rerun()

    st.divider()

    # CALENDAR HEADINGS

    weekdays = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]

    heading_cols = st.columns(7)

    for index, weekday in enumerate(weekdays):
        heading_cols[index].markdown(f"**{weekday}**")

    # CALENDAR GRID

    month_calendar = calendar.monthcalendar(
        current_month.year,
        current_month.month
    )

    for week in month_calendar:

        day_cols = st.columns(7)

        for index, day_number in enumerate(week):

            with day_cols[index]:

                if day_number == 0:
                    st.write(" ")

                else:

                    selected_date = date(
                        current_month.year,
                        current_month.month,
                        day_number
                    )

                    if selected_date == today:
                        st.markdown(
                            f"**:blue[{day_number} — TODAY]**"
                        )
                    else:
                        st.markdown(f"**{day_number}**")

                    day_tasks = get_tasks_for_date(
                        all_tasks,
                        selected_date
                    )

                    for task in day_tasks[:3]:

                        if task["done"]:
                            st.caption(
                                f"✅ {escape(task['title'])}"
                            )
                        else:
                            st.caption(
                                f"📌 {escape(task['title'])}"
                            )

                    if len(day_tasks) > 3:
                        st.caption(
                            f"+ {len(day_tasks) - 3} more"
                        )

                    if day_tasks:
                        st.caption(
                            f"{len(day_tasks)} task(s)"
                        )

    st.divider()

    st.subheader("📌 Selected Month Tasks")

    month_tasks = [
        task for task in all_tasks
        if get_deadline(task).year == current_month.year
        and get_deadline(task).month == current_month.month
    ]

    month_tasks.sort(key=get_deadline)

    if month_tasks:

        for task in month_tasks:

            status = get_task_status(task, today)

            st.write(
                f"**{task['title']}** — "
                f"{task['deadline']} | "
                f"{task['subject']} | "
                f"{status}"
            )

    else:
        st.info("No tasks scheduled for this month.")


# ==================================
# ANALYTICS PAGE
# ==================================

elif selected_page == "Analytics":

    st.title("📊 Study Analytics")

    st.caption(
        "Understand your productivity and study progress."
    )

    # OVERVIEW METRICS

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Tasks",
        summary["total"]
    )

    col2.metric(
        "Completion Rate",
        f"{summary['percent']}%"
    )

    col3.metric(
        "Overdue Tasks",
        len(overdue_tasks)
    )

    col4.metric(
        "Completed Tasks",
        len(completed_tasks)
    )

    st.divider()

    if all_tasks:

        # SUBJECT-WISE PROGRESS

        st.subheader("📚 Subject-wise Progress")

        subject_data = []

        for subject_name in SUBJECTS:

            subject_tasks = [
                task for task in all_tasks
                if task["subject"] == subject_name
            ]

            completed_count = sum(
                1 for task in subject_tasks
                if task["done"]
            )

            pending_count = sum(
                1 for task in subject_tasks
                if not task["done"]
            )

            subject_data.append({
                "Subject": subject_name,
                "Completed": completed_count,
                "Pending": pending_count
            })

        subject_df = pd.DataFrame(subject_data)

        st.bar_chart(
            subject_df,
            x="Subject",
            y=["Completed", "Pending"],
            color=["#22d3ee", "#8b5cf6"]
        )

        st.divider()

        # PRIORITY DISTRIBUTION

        st.subheader("🎯 Priority Distribution")

        priority_data = []

        for priority_name in PRIORITIES:

            count = sum(
                1 for task in all_tasks
                if task["priority"] == priority_name
            )

            priority_data.append({
                "Priority": priority_name,
                "Tasks": count
            })

        priority_df = pd.DataFrame(priority_data)

        st.bar_chart(
            priority_df,
            x="Priority",
            y="Tasks",
            color="#a78bfa"
        )

        st.divider()

        # COMPLETION DONUT CHART

        st.subheader("🍩 Task Completion Breakdown")

        donut_col1, donut_col2 = st.columns([1, 1])

        with donut_col1:

            donut_data = pd.DataFrame({
                "Status": ["Completed", "Pending"],
                "Tasks": [
                    len(completed_tasks),
                    len(pending_tasks)
                ]
            })

            donut_spec = {
                "mark": {
                    "type": "arc",
                    "innerRadius": 80,
                    "outerRadius": 130,
                    "cornerRadius": 5
                },
                "encoding": {
                    "theta": {
                        "field": "Tasks",
                        "type": "quantitative"
                    },
                    "color": {
                        "field": "Status",
                        "type": "nominal",
                        "scale": {
                            "domain": ["Completed", "Pending"],
                            "range": ["#22d3ee", "#8b5cf6"]
                        },
                        "legend": {
                            "orient": "bottom",
                            "labelColor": "#e2e8f0"
                        }
                    },
                    "tooltip": [
                        {"field": "Status"},
                        {"field": "Tasks"}
                    ]
                },
                "view": {"stroke": None},
                "background": "transparent"
            }

            st.vega_lite_chart(
                donut_data,
                donut_spec,
                use_container_width=True
            )

        with donut_col2:

            st.metric(
                "Total Tasks",
                summary["total"]
            )

            st.metric(
                "Completed",
                len(completed_tasks)
            )

            st.metric(
                "Pending",
                len(pending_tasks)
            )

            st.progress(summary["percent"] / 100)

            st.write(
                f"**{summary['percent']}% completion rate**"
            )

        st.divider()

        # WEEKLY DEADLINE GRAPH

        st.subheader("📈 Weekly Deadline Overview")

        weekly_df = make_chart_data(all_tasks)

        st.line_chart(
            weekly_df.set_index("Day"),
            color=["#22d3ee", "#a78bfa"]
        )

        st.divider()

        # COMPLETION SUMMARY

        st.subheader("✅ Completion Summary")

        result_col1, result_col2 = st.columns(2)

        with result_col1:

            st.metric(
                "Completed Tasks",
                len(completed_tasks)
            )

            if summary["total"] > 0:
                st.progress(
                    len(completed_tasks) / summary["total"]
                )

        with result_col2:

            st.metric(
                "Pending Tasks",
                len(pending_tasks)
            )

            if summary["total"] > 0:
                st.progress(
                    len(pending_tasks) / summary["total"]
                )

    else:

        st.info(
            "Add some tasks to see your study analytics."
        )


# ==================================
# WEEKLY PLANNER PAGE
# ==================================

elif selected_page == "Weekly Planner":

    st.title("🗓️ Weekly Study Planner")

    st.caption(
        "Organize your study tasks for the next seven days."
    )

    week_end = today + timedelta(days=6)

    st.info(
        f"Planning period: {today} to {week_end}"
    )

    weekly_tasks = [
        task for task in all_tasks
        if today <= get_deadline(task) <= week_end
    ]

    weekly_tasks.sort(key=get_deadline)

    # WEEKLY OVERVIEW

    weekly_pending = [
        task for task in weekly_tasks
        if not task["done"]
    ]

    weekly_completed = [
        task for task in weekly_tasks
        if task["done"]
    ]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Weekly Tasks",
        len(weekly_tasks)
    )

    col2.metric(
        "Completed",
        len(weekly_completed)
    )

    col3.metric(
        "Remaining",
        len(weekly_pending)
    )

    st.divider()

    # WEEKLY GRAPH

    st.subheader("📈 Weekly Task Graph")

    weekly_df = make_chart_data(all_tasks)

    st.line_chart(
        weekly_df.set_index("Day"),
        color=["#22d3ee", "#a78bfa"]
    )

    st.divider()

    # GROUP TASKS BY DAY

    for day_offset in range(7):

        current_day = today + timedelta(days=day_offset)

        day_tasks = get_tasks_for_date(
            weekly_tasks,
            current_day
        )

        if current_day == today:

            st.subheader(
                f"📍 Today — {current_day.strftime('%A, %d %B')}"
            )

        else:

            st.subheader(
                f"📅 {current_day.strftime('%A, %d %B')}"
            )

        if day_tasks:

            for task in day_tasks:

                status = get_task_status(task, today)

                if task["done"]:

                    st.success(
                        f"✅ {task['title']} — "
                        f"{task['subject']} | {status}"
                    )

                else:

                    st.markdown(
                        f"**{get_priority_label(task['priority'])}: "
                        f"{plain(task['title'])}**"
                    )

                    st.caption(
                        f"{task['subject']} | {status}"
                    )

        else:

            st.caption(
                "No tasks planned for this day."
            )

        st.divider()

    # WEEKLY PROGRESS

    st.subheader("📊 Weekly Progress")

    if weekly_tasks:

        weekly_percent = round(
            len(weekly_completed) / len(weekly_tasks) * 100
        )

        st.progress(weekly_percent / 100)

        st.write(
            f"**{weekly_percent}% completed** — "
            f"{len(weekly_completed)} of "
            f"{len(weekly_tasks)} weekly tasks"
        )

    else:

        st.info(
            "No tasks scheduled for the next seven days."
        )
