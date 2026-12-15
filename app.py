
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
# LOAD DATASET
# ==========================================

@st.cache_data
def load_data():
    data = pd.read_csv("EduPro_Master_Dataset.csv")
    data["TransactionDate"] = pd.to_datetime(data["TransactionDate"])
    return data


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


master_data = load_data()
# ==========================================
# DASHBOARD TITLE
# ==========================================

st.title("🎓 EduPro - Learner Analytics Dashboard")
st.markdown(
    "### Learner Demographics and Course Enrollment Behavior Analysis"
)
st.divider()

# ==========================================
# SIDEBAR FILTERS
# ==========================================

st.sidebar.title("🔍 Dashboard Filters")

filtered_data = master_data.copy()

def add_filter(column, label):
    global filtered_data

    options = sorted(filtered_data[column].dropna().unique().tolist())

    selected = st.sidebar.multiselect(
        label,
        options,
        default=options
    )

    if selected:
        filtered_data = filtered_data[
            filtered_data[column].isin(selected)
        ]
    else:
        filtered_data = filtered_data.iloc[0:0]

add_filter("AgeGroup", "Learner Age Group")
add_filter("LearnerGender", "Learner Gender")
add_filter("CourseCategory", "Course Category")
add_filter("CourseLevel", "Course Level")
add_filter("EnrollmentType", "Enrollment Type")

# ==========================================
# KPI CALCULATIONS
# ==========================================

total_transactions = len(filtered_data)
total_learners = filtered_data["UserID"].nunique()
total_courses = filtered_data["CourseID"].nunique()
total_revenue = filtered_data["Amount"].sum()

# ==========================================
# KPI DISPLAY
# ==========================================

st.subheader("📊 Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Transactions", f"{total_transactions:,}")
col2.metric("Total Learners", f"{total_learners:,}")
col3.metric("Total Courses", f"{total_courses:,}")
col4.metric("Total Revenue", f"₹{total_revenue:,.2f}")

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

    st.plotly_chart(fig, use_container_width=True)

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

    st.plotly_chart(fig, use_container_width=True)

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
        title="Course Category Enrollment",
        color="Enrollments",
        text="Enrollments"
    )

    fig.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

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

    st.plotly_chart(fig, use_container_width=True)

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

st.plotly_chart(fig, use_container_width=True)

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
        title="Revenue by Course Category",
        color="Total_Revenue"
    )

    fig.update_layout(xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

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

    st.plotly_chart(fig, use_container_width=True)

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
st.plotly_chart(fig, use_container_width=True)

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

monthly_data["Month"] = monthly_data["TransactionMonth"].map(
    {
        1: "Jan", 2: "Feb", 3: "Mar",
        4: "Apr", 5: "May", 6: "Jun",
        7: "Jul", 8: "Aug", 9: "Sep",
        10: "Oct", 11: "Nov", 12: "Dec"
    }
)

col1, col2 = st.columns(2)

with col1:
    fig = px.line(
        monthly_data,
        x="Month",
        y="Enrollments",
        markers=True,
        title="Monthly Enrollment Trend"
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:
    fig = px.line(
        monthly_data,
        x="Month",
        y="Revenue",
        markers=True,
        title="Monthly Revenue Trend"
    )

    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# KEY BUSINESS INSIGHTS
# ==========================================

st.header("💡 Key Business Insights")

if not filtered_data.empty:

    # Most popular course category
    category_counts = filtered_data["CourseCategory"].value_counts()
    popular_category = category_counts.idxmax()
    popular_category_count = category_counts.max()

    # Highest revenue-generating category
    category_revenue = (
        filtered_data.groupby("CourseCategory")["Amount"].sum()
    )
    highest_revenue_category = category_revenue.idxmax()
    highest_revenue = category_revenue.max()

    # Most popular course level
    level_counts = filtered_data["CourseLevel"].value_counts()
    popular_level = level_counts.idxmax()

    # Free and paid enrollment percentages
    paid_percentage = (
        filtered_data["EnrollmentType"].eq("Paid").mean() * 100
    )
    free_percentage = (
        filtered_data["EnrollmentType"].eq("Free").mean() * 100
    )

    col1, col2 = st.columns(2)

    with col1:
        st.info(
            f"🏆 **Most Popular Category:** {popular_category} "
            f"({popular_category_count:,} enrollments)"
        )

        st.info(
            f"📈 **Highest Revenue Category:** "
            f"{highest_revenue_category} "
            f"(₹{highest_revenue:,.2f})"
        )

    with col2:
        st.info(
            f"📚 **Most Popular Course Level:** {popular_level}"
        )

        st.info(
            f"💰 **Paid Enrollments:** {paid_percentage:.2f}% "
            f"| **Free Enrollments:** {free_percentage:.2f}%"
        )

else:
    st.warning("No data available for the selected filters.")

st.divider()

# ==========================================
# DATASET PREVIEW
# ==========================================
st.subheader("📥 Download Filtered Dataset")

csv_data = filtered_data.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Dataset as CSV",
    data=csv_data,
    file_name="EduPro_Filtered_Dataset.csv",
    mime="text/csv"
)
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
    use_container_width=True
)

st.caption(
    "EduPro Analytics Dashboard | Data Analysis Project | 2025"
)
