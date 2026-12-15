
import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="EduPro Analytics Dashboard",
    page_icon="🎓",
    layout="wide"
)

# ==========================================
# CUSTOM DESIGN
# ==========================================

st.markdown("""
<style>
.main {
    background-color: #f7f9fc;
}
[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 10px;
    border: 1px solid #e5e7eb;
}
h1, h2, h3 {
    color: #243b53;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# LOAD DATASET
# ==========================================

@st.cache_data
def load_data():
    data = pd.read_csv("EduPro_Master_Dataset.csv")
    data["TransactionDate"] = pd.to_datetime(
        data["TransactionDate"]
    )
    return data


master_data = load_data()

# ==========================================
# CHART FORMATTING FUNCTION
# ==========================================

def format_chart(fig):
    fig.update_layout(
        template="plotly_white",
        font=dict(size=13),
        title_font=dict(size=18),
        margin=dict(l=40, r=40, t=60, b=40),
        hoverlabel=dict(font_size=13)
    )
    return fig


# ==========================================
# DASHBOARD TITLE
# ==========================================

st.title("🎓 EduPro Analytics Dashboard")

st.markdown(
    "### Learner Demographics and Course Enrollment Behavior Analysis"
)

st.caption("Interactive Educational Data Analytics | 2025")

st.divider()

# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.title("🔍 Dashboard Filters")
st.sidebar.markdown("Select filters to explore the data.")

filtered_data = master_data.copy()

filter_columns = {
    "AgeGroup": "Learner Age Group",
    "LearnerGender": "Learner Gender",
    "CourseCategory": "Course Category",
    "CourseLevel": "Course Level",
    "EnrollmentType": "Enrollment Type"
}

for column, label in filter_columns.items():

    options = sorted(
        filtered_data[column].dropna().unique().tolist()
    )

    selected = st.sidebar.multiselect(
        label,
        options,
        default=options
    )

    filtered_data = filtered_data[
        filtered_data[column].isin(selected)
    ]

if st.sidebar.button("Reset Filters"):
    st.rerun()

st.sidebar.divider()
st.sidebar.caption("EduPro Analytics Dashboard")

# ==========================================
# CHECK FILTERED DATA
# ==========================================

if filtered_data.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# ==========================================
# KPI CALCULATIONS
# ==========================================

total_transactions = len(filtered_data)
total_learners = filtered_data["UserID"].nunique()
total_courses = filtered_data["CourseID"].nunique()
total_revenue = filtered_data["Amount"].sum()

average_transaction = filtered_data["Amount"].mean()

# ==========================================
# KPI DISPLAY
# ==========================================

st.header("📊 Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Transactions",
    f"{total_transactions:,}"
)

col2.metric(
    "Total Learners",
    f"{total_learners:,}"
)

col3.metric(
    "Total Courses",
    f"{total_courses:,}"
)

col4.metric(
    "Total Revenue",
    f"₹{total_revenue:,.2f}"
)

col1, col2 = st.columns(2)

col1.metric(
    "Average Transaction Amount",
    f"₹{average_transaction:,.2f}"
)

col2.metric(
    "Paid Enrollments",
    f"{(filtered_data['EnrollmentType'] == 'Paid').sum():,}"
)

st.divider()

# ==========================================
# LEARNER DEMOGRAPHICS
# ==========================================

st.header("👥 Learner Demographics")

col1, col2 = st.columns(2)

with col1:

    age_data = (
        filtered_data.groupby("AgeGroup")["UserID"]
        .nunique()
        .reset_index(name="Learner_Count")
    )

    fig = px.bar(
        age_data,
        x="AgeGroup",
        y="Learner_Count",
        color="AgeGroup",
        title="Learner Distribution by Age Group",
        text="Learner_Count"
    )

    st.plotly_chart(
        format_chart(fig),
        use_container_width=True
    )

with col2:

    gender_data = (
        filtered_data.groupby("LearnerGender")["UserID"]
        .nunique()
        .reset_index(name="Learner_Count")
    )

    fig = px.pie(
        gender_data,
        names="LearnerGender",
        values="Learner_Count",
        title="Learner Gender Distribution",
        hole=0.4
    )

    st.plotly_chart(
        format_chart(fig),
        use_container_width=True
    )

st.divider()

# ==========================================
# COURSE ENROLLMENT ANALYSIS
# ==========================================

st.header("📚 Course Enrollment Analysis")

col1, col2 = st.columns(2)

with col1:

    category_data = (
        filtered_data.groupby("CourseCategory")
        .size()
        .reset_index(name="Enrollments")
        .sort_values("Enrollments", ascending=False)
    )

    fig = px.bar(
        category_data,
        x="CourseCategory",
        y="Enrollments",
        color="Enrollments",
        title="Enrollment by Course Category",
        text="Enrollments"
    )

    fig.update_layout(xaxis_tickangle=-45)

    st.plotly_chart(
        format_chart(fig),
        use_container_width=True
    )

with col2:

    enrollment_data = (
        filtered_data.groupby("EnrollmentType")
        .size()
        .reset_index(name="Enrollments")
    )

    fig = px.pie(
        enrollment_data,
        names="EnrollmentType",
        values="Enrollments",
        title="Free vs Paid Enrollment",
        hole=0.4
    )

    st.plotly_chart(
        format_chart(fig),
        use_container_width=True
    )

# Course level distribution

level_data = (
    filtered_data.groupby("CourseLevel")
    .size()
    .reset_index(name="Enrollments")
)

fig = px.bar(
    level_data,
    x="CourseLevel",
    y="Enrollments",
    color="CourseLevel",
    title="Course Level Distribution",
    text="Enrollments"
)

st.plotly_chart(
    format_chart(fig),
    use_container_width=True
)

st.divider()

# ==========================================
# REVENUE ANALYSIS
# ==========================================

st.header("💰 Revenue Analysis")

col1, col2 = st.columns(2)

with col1:

    category_revenue = (
        filtered_data.groupby("CourseCategory")["Amount"]
        .sum()
        .reset_index(name="Total_Revenue")
        .sort_values("Total_Revenue", ascending=False)
    )

    fig = px.bar(
        category_revenue,
        x="CourseCategory",
        y="Total_Revenue",
        color="Total_Revenue",
        title="Revenue by Course Category"
    )

    fig.update_layout(xaxis_tickangle=-45)

    st.plotly_chart(
        format_chart(fig),
        use_container_width=True
    )

with col2:

    payment_data = (
        filtered_data.groupby("PaymentMethod")["Amount"]
        .sum()
        .reset_index(name="Total_Revenue")
    )

    fig = px.pie(
        payment_data,
        names="PaymentMethod",
        values="Total_Revenue",
        title="Revenue by Payment Method",
        hole=0.4
    )

    st.plotly_chart(
        format_chart(fig),
        use_container_width=True
    )

# Top 10 revenue generating courses

top_courses = (
    filtered_data.groupby("CourseName")
    .agg(
        Total_Revenue=("Amount", "sum"),
        Total_Enrollments=("TransactionID", "count")
    )
    .reset_index()
    .sort_values("Total_Revenue", ascending=False)
    .head(10)
)

fig = px.bar(
    top_courses,
    x="CourseName",
    y="Total_Revenue",
    color="Total_Revenue",
    title="Top 10 Revenue-Generating Courses",
    hover_data=["Total_Enrollments"]
)

fig.update_layout(xaxis_tickangle=-45)

st.plotly_chart(
    format_chart(fig),
    use_container_width=True
)

st.divider()

# ==========================================
# MONTHLY TRENDS
# ==========================================

st.header("📅 Monthly Trends")

monthly_data = (
    filtered_data.groupby("TransactionMonth")
    .agg(
        Enrollments=("TransactionID", "count"),
        Revenue=("Amount", "sum")
    )
    .reset_index()
    .sort_values("TransactionMonth")
)

month_names = {
    1: "Jan", 2: "Feb", 3: "Mar",
    4: "Apr", 5: "May", 6: "Jun",
    7: "Jul", 8: "Aug", 9: "Sep",
    10: "Oct", 11: "Nov", 12: "Dec"
}

monthly_data["Month"] = monthly_data[
    "TransactionMonth"
].map(month_names)

col1, col2 = st.columns(2)

with col1:

    fig = px.line(
        monthly_data,
        x="Month",
        y="Enrollments",
        markers=True,
        title="Monthly Enrollment Trend"
    )

    st.plotly_chart(
        format_chart(fig),
        use_container_width=True
    )

with col2:

    fig = px.line(
        monthly_data,
        x="Month",
        y="Revenue",
        markers=True,
        title="Monthly Revenue Trend"
    )

    st.plotly_chart(
        format_chart(fig),
        use_container_width=True
    )

st.divider()

# ==========================================
# KEY BUSINESS INSIGHTS
# ==========================================

st.header("💡 Key Business Insights")

category_counts = filtered_data[
    "CourseCategory"
].value_counts()

category_revenue = filtered_data.groupby(
    "CourseCategory"
)["Amount"].sum()

level_counts = filtered_data[
    "CourseLevel"
].value_counts()

popular_category = category_counts.idxmax()
highest_revenue_category = category_revenue.idxmax()
popular_level = level_counts.idxmax()

paid_percentage = (
    (filtered_data["EnrollmentType"] == "Paid").mean() * 100
)

free_percentage = (
    (filtered_data["EnrollmentType"] == "Free").mean() * 100
)

col1, col2 = st.columns(2)

with col1:

    st.info(
        f"🏆 **Most Popular Category:** {popular_category} "
        f"({category_counts.max():,} enrollments)"
    )

    st.info(
        f"📈 **Highest Revenue Category:** "
        f"{highest_revenue_category} "
        f"(₹{category_revenue.max():,.2f})"
    )

with col2:

    st.info(
        f"📚 **Most Popular Course Level:** {popular_level}"
    )

    st.info(
        f"💰 **Paid Enrollments:** {paid_percentage:.2f}% "
        f"| **Free Enrollments:** {free_percentage:.2f}%"
    )

st.divider()

# ==========================================
# DOWNLOAD FILTERED DATASET
# ==========================================

st.header("📥 Download Filtered Dataset")

# Exclude personal information from exports
safe_columns = [
    column for column in filtered_data.columns
    if column not in ["UserName", "Email"]
]

download_data = filtered_data[safe_columns]

csv_data = download_data.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Dataset (CSV)",
    data=csv_data,
    file_name="EduPro_Filtered_Dataset.csv",
    mime="text/csv"
)

st.caption(
    "Personal names and email addresses are excluded from downloads."
)

st.divider()

# ==========================================
# DATASET PREVIEW
# ==========================================

st.header("📋 Dataset Preview")

preview_columns = [
    "TransactionID",
    "LearnerAge",
    "LearnerGender",
    "CourseName",
    "CourseCategory",
    "CourseLevel",
    "EnrollmentType",
    "Amount",
    "TransactionDate"
]

st.dataframe(
    filtered_data[preview_columns].head(10),
    use_container_width=True,
    hide_index=True
)

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "EduPro Analytics Dashboard | Data Analysis Project | 2025"
)
