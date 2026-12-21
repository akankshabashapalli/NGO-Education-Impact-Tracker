
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Bright Future Foundation",
    page_icon="📚",
    layout="wide"
)

# ==========================================
# 2. COLOUR THEME AND CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #EDF6F4;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #123B46;
}

[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

/* Main page headings - BLACK */
[data-testid="stMain"] h1 {
    color: #000000 !important;
}

/* Other headings remain teal */
h2, h3 {
    color: #247E7D !important;
}

p, label, .stMarkdown {
    color: #405D61;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 20px;
    border-radius: 13px;
    border: 1px solid #D2E6E2;
    border-top: 4px solid #159A9C;
    box-shadow: 0 3px 10px rgba(18,59,70,0.06);
}

[data-testid="stMetricValue"] {
    color: #176B70 !important;
    font-weight: bold;
}

[data-testid="stMetricLabel"] {
    color: #526B6B !important;
}

/* Download buttons */
[data-testid="stDownloadButton"] button {
    background-color: #D7EDE8 !important;
    color: #173B3B !important;
    border: 1px solid #A9D2C9 !important;
    border-radius: 9px;
    font-weight: 600;
    padding: 9px 16px;
}

[data-testid="stDownloadButton"] button p {
    color: #173B3B !important;
}

[data-testid="stDownloadButton"] button:hover {
    background-color: #D17C38 !important;
    border-color: #D17C38 !important;
    color: #FFFFFF !important;
}

[data-testid="stDownloadButton"] button:hover p {
    color: #FFFFFF !important;
}

/* Navigation buttons */
.stButton > button {
    background-color: #159A9C;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
}

/* Tables */
[data-testid="stDataFrame"] {
    border: none !important;
    border-radius: 10px;
    overflow: hidden;
}

/* Select boxes */
div[data-baseweb="select"] > div {
    border-radius: 8px;
    border-color: #B9D8D2;
}

/* Dividers */
hr {
    border-color: #D2E6E2;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. LOAD DATA
# ==========================================

try:

    with st.spinner("Loading programme data... Please wait."):

        students_df = pd.read_csv("data/students.csv")

        attendance_df = pd.read_csv("data/attendance.csv")

        assessments_df = pd.read_csv("data/assessments.csv")

        attendance_df["date"] = pd.to_datetime(
            attendance_df["date"],
            errors="coerce"
        )

        students_df["enrolment_date"] = pd.to_datetime(
            students_df["enrolment_date"],
            errors="coerce"
        )

except Exception as e:

    st.error(f"Unable to load programme data: {e}")
    st.stop()


# ==========================================
# 4. VALIDATE DATA
# ==========================================

required_students = [
    "student_id", "age", "location", "enrolment_date"
]

required_attendance = [
    "student_id", "date", "status"
]

required_assessments = [
    "student_id",
    "initial_reading_score",
    "final_reading_score"
]

if not all(c in students_df.columns for c in required_students):
    st.error("Required columns are missing from students.csv.")
    st.stop()

if not all(c in attendance_df.columns for c in required_attendance):
    st.error("Required columns are missing from attendance.csv.")
    st.stop()

if not all(c in assessments_df.columns for c in required_assessments):
    st.error("Required columns are missing from assessments.csv.")
    st.stop()


# ==========================================
# 5. COLOUR PALETTE FOR CHARTS
# ==========================================

area_colors = [
    "#7B61A8",
    "#E58A3A",
    "#159A9C",
    "#3F78A8"
]

area_color_map = {
    "Nagole": "#7B61A8",
    "Uppal": "#E58A3A",
    "LB Nagar": "#159A9C",
    "Dilsukhnagar": "#3F78A8"
}

teal = "#167D83"
turquoise = "#39A9A5"
orange = "#E49A55"
blue = "#6489B5"


# ==========================================
# 6. CALCULATE METRICS
# ==========================================

total_students = students_df["student_id"].nunique()

total_sessions = attendance_df["date"].nunique()

total_records = len(attendance_df)

present_records = (
    attendance_df["status"]
    .astype(str)
    .str.strip()
    .str.lower() == "present"
).sum()

attendance_percentage = (
    present_records / total_records * 100
    if total_records else 0
)

assessments_df["improvement"] = (
    assessments_df["final_reading_score"]
    - assessments_df["initial_reading_score"]
)

average_improvement = assessments_df["improvement"].mean()

average_initial_score = assessments_df[
    "initial_reading_score"
].mean()

average_final_score = assessments_df[
    "final_reading_score"
].mean()


# Student attendance

attendance_copy = attendance_df.copy()

attendance_copy["present"] = (
    attendance_copy["status"]
    .astype(str)
    .str.strip()
    .str.lower() == "present"
).astype(int)

student_attendance = (
    attendance_copy.groupby("student_id")["present"]
    .mean()
    .mul(100)
    .reset_index(name="attendance_percentage")
)

low_attendance = student_attendance[
    student_attendance["attendance_percentage"] < 75
]

student_report = (
    students_df
    .merge(student_attendance, on="student_id", how="left")
    .merge(
        assessments_df[
            [
                "student_id",
                "initial_reading_score",
                "final_reading_score",
                "improvement"
            ]
        ],
        on="student_id",
        how="left"
    )
)


# ==========================================
# 7. TABLE STYLING
# ==========================================

def style_table(df):

    return (
        df.style
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("background-color", "#176B70"),
                    ("color", "white"),
                    ("font-weight", "bold"),
                    ("text-align", "center"),
                    ("padding", "12px"),
                    ("border", "none")
                ]
            },
            {
                "selector": "td",
                "props": [
                    ("color", "#29484B"),
                    ("padding", "10px"),
                    ("text-align", "center"),
                    ("border-bottom", "1px solid #D7E8E4"),
                    ("border-left", "none"),
                    ("border-right", "none")
                ]
            },
            {
                "selector": "tbody tr:nth-child(even)",
                "props": [
                    ("background-color", "#EAF4F2")
                ]
            },
            {
                "selector": "tbody tr:nth-child(odd)",
                "props": [
                    ("background-color", "#FFFFFF")
                ]
            }
        ])
        .format(precision=1)
    )


# ==========================================
# 8. CHART LAYOUT HELPER
# ==========================================

def clean_chart(fig, x_title=None, y_title=None):

    fig.update_layout(
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color="#405D61",
            size=13
        ),
        margin=dict(l=25, r=25, t=35, b=25),
        xaxis=dict(
            title=x_title,
            showgrid=False,
            showline=False,
            zeroline=False
        ),
        yaxis=dict(
            title=y_title,
            showgrid=False,
            showline=False,
            zeroline=False
        ),
        legend=dict(
            bgcolor="rgba(255,255,255,0)"
        )
    )

    return fig


# ==========================================
# 9. SIDEBAR
# ==========================================

with st.sidebar:

    st.title("📚 Bright Future")

    st.caption("FOUNDATION")

    st.markdown("---")

    st.subheader("Education Impact Tracker")

    st.write(
        "Supporting children through learning and education."
    )

    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        [
            "Home",
            "Programme Overview",
            "Student Details",
            "Attendance Analysis",
            "Learning Progress",
            "Reports & Data Quality"
        ]
    )

    st.markdown("---")

    st.caption("Programme Year: 2026")

    st.caption("Educate • Empower • Grow")


# ==========================================
# 10. HOME PAGE
# ==========================================

if page == "Home":

    st.markdown(
        "<h1 style='color: black;'>Welcome to Bright Future Foundation</h1>",
        unsafe_allow_html=True
    )

    st.subheader("Education Impact Tracker")

    st.write(
        "A programme monitoring dashboard designed to understand "
        "student enrolment, attendance and reading development."
    )

    st.markdown("---")

    image_path = Path("assets/children_reading.JPG")

    if image_path.exists():

        st.image(
            str(image_path),
            use_container_width=True
        )

    else:

        st.warning(
            "Image not found. Check assets/children_reading.JPG"
        )

    st.markdown("---")

    # Our mission

    st.markdown("""
    <h2 style="color:#176B70;">
        Our Mission
    </h2>

    <p style="
        color:#526B6B;
        font-size:16px;
        line-height:1.7;
    ">
        To encourage children's learning, strengthen reading skills
        and create opportunities for a brighter future through
        education and community support.
    </p>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown("""
        <div style="
            background:#FFFFFF;
            padding:20px;
            border-radius:12px;
            border-top:5px solid #167D83;
            min-height:145px;
        ">
            <h3 style="color:#167D83;">📖 Educate</h3>
            <p style="color:#526B6B;">
                Encourage learning and reading opportunities.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
        <div style="
            background:#FFFFFF;
            padding:20px;
            border-radius:12px;
            border-top:5px solid #39A9A5;
            min-height:145px;
        ">
            <h3 style="color:#258C89;">🌱 Empower</h3>
            <p style="color:#526B6B;">
                Build confidence and essential learning skills.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col3:

        st.markdown("""
        <div style="
            background:#FFFFFF;
            padding:20px;
            border-radius:12px;
            border-top:5px solid #E49A55;
            min-height:145px;
        ">
            <h3 style="color:#C47A35;">⭐ Grow</h3>
            <p style="color:#526B6B;">
                Help children discover their potential.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.subheader("Our Inspiration")

    st.markdown("""
    > **“Every child deserves the opportunity to learn today
    > and create a brighter tomorrow.”**
    """)

    st.write(
        "Together, we can make education a pathway to opportunity."
    )

    st.markdown("---")

    st.subheader("Our Programme at a Glance")

    c1, c2, c3 = st.columns(3)

    c1.metric("Students Enrolled", total_students)

    c2.metric("Learning Sessions", total_sessions)

    c3.metric(
        "Average Attendance",
        f"{attendance_percentage:.1f}%"
    )

    st.info(
        "Explore the navigation menu to learn more about "
        "the programme and its progress."
    )


# ==========================================
# 11. PROGRAMME OVERVIEW
# ==========================================

elif page == "Programme Overview":

    st.title("Programme Overview")

    st.write(
        "Monitor student enrolment, attendance and reading progress."
    )

    st.markdown("---")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Students Enrolled", total_students)

    c2.metric("Total Sessions", total_sessions)

    c3.metric(
        "Average Attendance",
        f"{attendance_percentage:.1f}%"
    )

    c4.metric(
        "Reading Improvement",
        f"{average_improvement:.1f} points"
    )

    st.markdown("---")

    st.subheader("Student Distribution by Area")

    area_data = (
        students_df["location"]
        .value_counts()
        .reset_index()
    )

    area_data.columns = ["Area", "Students"]

    fig_area = px.bar(
        area_data,
        x="Area",
        y="Students",
        color="Area",
        text="Students",
        color_discrete_map=area_color_map
    )

    fig_area.update_traces(
        textposition="outside",
        marker_line_width=0,
        textfont_color="#405D61"
    )

    clean_chart(
        fig_area,
        "Area",
        "Number of Students"
    )

    fig_area.update_layout(showlegend=False)

    st.plotly_chart(
        fig_area,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("Programme Insights")

    insight_items = []

    if attendance_percentage >= 75:

        insight_items.append(
            f"Overall attendance is {attendance_percentage:.1f}%, "
            "which is above the 75% monitoring threshold."
        )

    else:

        insight_items.append(
            f"Overall attendance is {attendance_percentage:.1f}%. "
            "Attendance follow-up may be useful."
        )

    insight_items.append(
        f"{len(low_attendance)} students have attendance below 75%."
    )

    if average_improvement > 0:

        insight_items.append(
            f"Average reading scores increased by "
            f"{average_improvement:.1f} points."
        )

    else:

        insight_items.append(
            "Reading assessment scores need further review."
        )

    for item in insight_items:

        st.markdown(f"- {item}")

    st.caption(
        "These are rule-based descriptive insights, not "
        "predictions from a trained AI model."
    )


# ==========================================
# 12. STUDENT DETAILS
# ==========================================

elif page == "Student Details":

    st.title("Student Details")

    st.write("View and search student programme records.")

    st.markdown("---")

    search_student = st.text_input(
        "Search by Student ID"
    )

    selected_area = st.selectbox(
        "Filter by Area",
        ["All Areas"] + sorted(
            students_df["location"].dropna().unique().tolist()
        )
    )

    filtered_students = student_report.copy()

    if search_student:

        filtered_students = filtered_students[
            filtered_students["student_id"].str.contains(
                search_student,
                case=False,
                na=False
            )
        ]

    if selected_area != "All Areas":

        filtered_students = filtered_students[
            filtered_students["location"] == selected_area
        ]

    st.metric(
        "Students Displayed",
        len(filtered_students)
    )

    student_display = filtered_students.copy()

    student_display["enrolment_date"] = (
        student_display["enrolment_date"].dt.strftime("%d-%m-%Y")
    )

    student_display = student_display.rename(
        columns={
            "student_id": "Student ID",
            "age": "Age",
            "location": "Area",
            "enrolment_date": "Enrolment Date",
            "enrolment_time": "Enrolment Time",
            "attendance_percentage": "Attendance %",
            "initial_reading_score": "Initial Reading Score",
            "final_reading_score": "Final Reading Score",
            "improvement": "Reading Improvement"
        }
    )

    st.dataframe(
        style_table(student_display),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Student Details",
        data=filtered_students.to_csv(index=False),
        file_name="student_details.csv",
        mime="text/csv"
    )


# ==========================================
# 13. ATTENDANCE ANALYSIS
# ==========================================

elif page == "Attendance Analysis":

    st.title("Attendance Analysis")

    st.write(
        "Explore attendance records and session patterns."
    )

    st.markdown("---")

    valid_dates = attendance_df["date"].dropna()

    if not valid_dates.empty:

        min_date = valid_dates.min().date()
        max_date = valid_dates.max().date()

        selected_dates = st.date_input(
            "Select Attendance Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

        if (
            isinstance(selected_dates, tuple)
            and len(selected_dates) == 2
        ):

            start_date, end_date = selected_dates

            filtered_attendance = attendance_df[
                attendance_df["date"].dt.date.between(
                    start_date, end_date
                )
            ]

        else:

            filtered_attendance = attendance_df.copy()

    else:

        filtered_attendance = attendance_df.copy()

    filtered_present = (
        filtered_attendance["status"]
        .astype(str)
        .str.strip()
        .str.lower() == "present"
    ).sum()

    filtered_total = len(filtered_attendance)

    filtered_percentage = (
        filtered_present / filtered_total * 100
        if filtered_total else 0
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Attendance Rate",
        f"{filtered_percentage:.1f}%"
    )

    c2.metric("Present Records", filtered_present)

    c3.metric("Total Records", filtered_total)

    st.markdown("---")

    st.subheader("Attendance Trend")

    trend_data = filtered_attendance.copy()

    trend_data["present"] = (
        trend_data["status"]
        .astype(str)
        .str.strip()
        .str.lower() == "present"
    ).astype(int)

    trend_data = (
        trend_data.groupby("date")["present"]
        .mean()
        .mul(100)
        .reset_index(name="Attendance Percentage")
    )

    fig_trend = px.line(
        trend_data,
        x="date",
        y="Attendance Percentage",
        markers=True,
        color_discrete_sequence=[teal]
    )

    fig_trend.update_traces(
        line_width=3,
        marker_size=8
    )

    clean_chart(
        fig_trend,
        "Session Date",
        "Attendance Percentage"
    )

    st.plotly_chart(
        fig_trend,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("Students Requiring Attendance Follow-up")

    low_attendance_report = low_attendance.sort_values(
        "attendance_percentage"
    ).copy()

    low_attendance_report = low_attendance_report.rename(
        columns={
            "student_id": "Student ID",
            "attendance_percentage": "Attendance Percentage"
        }
    )

    st.dataframe(
        style_table(low_attendance_report),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    st.subheader("Attendance Records")

    attendance_display = filtered_attendance.copy()

    attendance_display["date"] = (
        attendance_display["date"].dt.strftime("%d-%m-%Y")
    )

    attendance_display = attendance_display.rename(
        columns={
            "student_id": "Student ID",
            "date": "Session Date",
            "demonstration_time": "Demonstration Time",
            "status": "Attendance Status"
        }
    )

    if "Demonstration Time" in attendance_display.columns:

        st.caption(
            "Session times are fictional demonstration times."
        )

    st.dataframe(
        style_table(attendance_display),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Attendance Report",
        data=filtered_attendance.to_csv(index=False),
        file_name="attendance_report.csv",
        mime="text/csv"
    )


# ==========================================
# 14. LEARNING PROGRESS
# ==========================================

elif page == "Learning Progress":

    st.title("Learning Progress")

    st.write(
        "Understand changes in students' reading assessment scores."
    )

    st.markdown("---")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Average Initial Score",
        f"{average_initial_score:.1f}"
    )

    c2.metric(
        "Average Final Score",
        f"{average_final_score:.1f}"
    )

    c3.metric(
        "Average Improvement",
        f"{average_improvement:.1f} points"
    )

    st.markdown("---")

    st.subheader("Initial vs Final Reading Scores")

    score_data = pd.DataFrame({
        "Assessment": [
            "Initial Score",
            "Final Score"
        ],
        "Average Reading Score": [
            average_initial_score,
            average_final_score
        ]
    })

    fig_scores = px.bar(
        score_data,
        x="Assessment",
        y="Average Reading Score",
        color="Assessment",
        text="Average Reading Score",
        color_discrete_sequence=[
            "#39A9A5",
            "#E49A55"
        ]
    )

    fig_scores.update_traces(
        texttemplate="%{text:.1f}",
        textposition="outside",
        marker_line_width=0
    )

    clean_chart(
        fig_scores,
        "Assessment",
        "Average Reading Score"
    )

    fig_scores.update_layout(
        showlegend=False,
        yaxis=dict(
            showgrid=False,
            range=[0, 100],
            title="Average Reading Score"
        )
    )

    st.plotly_chart(
        fig_scores,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("Reading Improvement by Area")

    area_progress = (
        student_report.groupby("location")["improvement"]
        .mean()
        .reset_index()
    )

    area_progress.columns = [
        "Area",
        "Average Reading Improvement"
    ]

    fig_progress = px.bar(
        area_progress,
        x="Area",
        y="Average Reading Improvement",
        color="Area",
        text="Average Reading Improvement",
        color_discrete_map=area_color_map
    )

    fig_progress.update_traces(
        texttemplate="%{text:.1f}",
        textposition="outside",
        marker_line_width=0
    )

    clean_chart(
        fig_progress,
        "Area",
        "Average Reading Improvement"
    )

    fig_progress.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig_progress,
        use_container_width=True
    )

    st.markdown("---")

    st.subheader("Programme Target vs Actual")

    target_data = pd.DataFrame({
        "Indicator": [
            "Attendance (%)",
            "Reading Improvement (points)"
        ],
        "Target": [
            90,
            15
        ],
        "Actual": [
            attendance_percentage,
            average_improvement
        ]
    })

    st.dataframe(
        style_table(target_data),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Learning Assessment Report",
        data=assessments_df.to_csv(index=False),
        file_name="learning_assessment_report.csv",
        mime="text/csv"
    )


# ==========================================
# 15. REPORTS & DATA QUALITY
# ==========================================

elif page == "Reports & Data Quality":

    st.title("Reports & Data Quality")

    st.write(
        "Review programme records and download datasets."
    )

    st.markdown("---")

    st.subheader("Data Quality Summary")

    quality_data = pd.DataFrame({
        "Dataset": [
            "Students",
            "Attendance",
            "Assessments"
        ],
        "Total Records": [
            len(students_df),
            len(attendance_df),
            len(assessments_df)
        ],
        "Missing Values": [
            students_df.isnull().sum().sum(),
            attendance_df.isnull().sum().sum(),
            assessments_df.isnull().sum().sum()
        ],
        "Duplicate Rows": [
            students_df.duplicated().sum(),
            attendance_df.duplicated().sum(),
            assessments_df.duplicated().sum()
        ]
    })

    st.dataframe(
        style_table(quality_data),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    st.subheader("Programme Summary")

    summary_data = pd.DataFrame({
        "Indicator": [
            "Total Students",
            "Total Sessions",
            "Total Attendance Records",
            "Average Attendance",
            "Average Reading Improvement"
        ],
        "Value": [
            total_students,
            total_sessions,
            total_records,
            f"{attendance_percentage:.1f}%",
            f"{average_improvement:.1f} points"
        ]
    })

    st.dataframe(
        style_table(summary_data),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    st.subheader("Programme Data Preview")

    # Student Dataset - ALL STUDENTS

    with st.expander("View Student Dataset"):

        student_preview = students_df.copy()

        student_preview["enrolment_date"] = (
            student_preview["enrolment_date"]
            .dt.strftime("%d-%m-%Y")
        )

        st.dataframe(
            style_table(student_preview),
            use_container_width=True,
            hide_index=True
        )

    # Attendance Dataset - ALL RECORDS

    with st.expander("View Attendance Dataset"):

        attendance_preview = attendance_df.copy()

        attendance_preview["date"] = (
            attendance_preview["date"]
            .dt.strftime("%d-%m-%Y")
        )

        st.dataframe(
            style_table(attendance_preview),
            use_container_width=True,
            hide_index=True
        )

    # Assessment Dataset - ALL RECORDS

    with st.expander("View Assessment Dataset"):

        st.dataframe(
            style_table(assessments_df),
            use_container_width=True,
            hide_index=True
        )

    st.markdown("---")

    st.subheader("Download Programme Datasets")

    c1, c2, c3 = st.columns(3)

    c1.download_button(
        "Download Students CSV",
        data=students_df.to_csv(index=False),
        file_name="students.csv",
        mime="text/csv"
    )

    c2.download_button(
        "Download Attendance CSV",
        data=attendance_df.to_csv(index=False),
        file_name="attendance.csv",
        mime="text/csv"
    )

    c3.download_button(
        "Download Assessments CSV",
        data=assessments_df.to_csv(index=False),
        file_name="assessments.csv",
        mime="text/csv"
    )

    st.markdown("---")

    st.caption(
        "Bright Future Foundation | Education Impact Tracker | 2026"
    )
