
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
    "Database Systems",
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
            "Status": "Completed" if task["done"] else "Pending"
        })

    return output.getvalue()


# ==================================
# PAGE CONFIGURATION
# ==================================

st.set_page_config(
    page_title="StudyBuddy",
    page_icon="📚",
    layout="wide"
)


# ==================================
# CUSTOM CSS
# ==================================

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

    div.stButton > button {
        border-radius: 10px;
        font-weight: 600;
        border: 1px solid #c7d2fe;
    }

    div.stButton > button:hover {
        border-color: #6366f1;
        color: #4338ca;
    }

    [data-testid="stForm"] {
        background: white;
        padding: 20px;
        border-radius: 16px;
        border: 1px solid #e5e7eb;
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
    today_for_calendar = date.today()

    st.session_state.calendar_month = date(
        today_for_calendar.year,
        today_for_calendar.month,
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
            st.success("Amazing! All tasks completed!")

        elif summary["percent"] >= 50:
            st.info("Great progress! Keep going.")

        else:
            st.info("Every completed task counts!")


    st.divider()


    # Deadline Reminders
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


    # Upcoming and Recent Tasks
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


    # Overdue Tasks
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

    st.title("My Tasks")

    st.caption(
        "Create, search, filter and manage your study tasks."
    )


    # ADD TASK
    st.subheader("➕ Add a New Task")

    with st.form(
        "add_task_form",
        clear_on_submit=True
    ):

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


    task_list = tasks.get_sorted_tasks(
        selected_subject
    )


    # Search filter
    query = search_query.strip().lower()

    if query:

        task_list = [
            task for task in task_list
            if query in task["title"].lower()
        ]


    # Status filter
    if selected_status != "All":

        task_list = [
            task for task in task_list
            if get_task_status(task, today) == selected_status
        ]


    # ==================================
    # EXPORT TASKS
    # ==================================

    st.download_button(
        label="⬇️ Export Tasks as CSV",
        data=create_csv(task_list),
        file_name="studybuddy_tasks.csv",
        mime="text/csv"
    )


    st.divider()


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


    # ==================================
    # DISPLAY TASKS
    # ==================================

    if not task_list:

        st.info("No matching tasks found.")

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


        # Done button
        if not task["done"]:

            if col2.button(
                "Done",
                key=f"done_{task['id']}"
            ):

                tasks.mark_done(task["id"])
                st.rerun()


        # Delete button
        if col3.button(
            "Delete",
            key=f"delete_{task['id']}"
        ):

            tasks.delete_task(task["id"])

            if st.session_state.editing_task_id == task["id"]:
                st.session_state.editing_task_id = None

            st.rerun()


        # Edit button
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


    # Month navigation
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


    # Calendar headings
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

        heading_cols[index].markdown(
            f"**{weekday}**"
        )


    # Calendar grid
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

                        st.markdown(
                            f"**{day_number}**"
                        )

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


    # Overview metrics
    col1, col2, col3 = st.columns(3)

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


    st.divider()


    if all_tasks:

        # Subject-wise progress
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
            y=["Completed", "Pending"]
        )


        st.divider()


        # Priority distribution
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
            y="Tasks"
        )


        st.divider()


        # Completion summary
        st.subheader("✅ Completion Summary")

        completed_count = len(completed_tasks)
        pending_count = len(pending_tasks)

        result_col1, result_col2 = st.columns(2)

        with result_col1:

            st.metric(
                "Completed Tasks",
                completed_count
            )

            if summary["total"] > 0:

                st.progress(
                    completed_count / summary["total"]
                )

        with result_col2:

            st.metric(
                "Pending Tasks",
                pending_count
            )

            if summary["total"] > 0:

                st.progress(
                    pending_count / summary["total"]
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


    # Weekly overview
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


    # Group tasks by day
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


    # Weekly progress
    st.subheader("📈 Weekly Progress")

    if weekly_tasks:

        weekly_percent = round(
            len(weekly_completed) / len(weekly_tasks) * 100
        )

        st.progress(
            weekly_percent / 100
        )

        st.write(
            f"**{weekly_percent}% completed** — "
            f"{len(weekly_completed)} of "
            f"{len(weekly_tasks)} weekly tasks"
        )

    else:

        st.info(
            "No tasks scheduled for the next seven days."
        )
