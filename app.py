
import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="EduPro Dashboard",
    page_icon="🎓",
    layout="wide"
)

# Load dataset
@st.cache_data
def load_data():
    data = pd.read_csv("data/EduPro_Master_Dataset.csv")
    return data

master_data = load_data()

# Dashboard title
st.title("🎓 EduPro - Learner Demographics & Course Enrollment")
st.markdown("### Interactive Data Analytics Dashboard")
st.divider()

# KPI calculations
total_transactions = len(master_data)
total_learners = master_data["UserID"].nunique()
total_courses = master_data["CourseID"].nunique()
total_revenue = master_data["Amount"].sum()

# Display KPIs
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Transactions", f"{total_transactions:,}")
col2.metric("Total Learners", f"{total_learners:,}")
col3.metric("Total Courses", total_courses)
col4.metric("Total Revenue", f"₹{total_revenue:,.2f}")

st.divider()

st.success("EduPro dataset loaded successfully!")

st.subheader("Dataset Preview")
st.dataframe(master_data.head(10), use_container_width=True)
