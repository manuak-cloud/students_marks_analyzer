import streamlit as st
import pandas as pd
import numpy as np
from fpdf import FPDF
import plotly.express as px
import os
import time

# ------------------- PAGE CONFIG -------------------
st.set_page_config(page_title="🎓 Student Marks Analyzer", layout="wide")

# ------------------- SPLASH / INTRO ANIMATION -------------------
# This section shows a simple animated intro at app startup
if "app_started" not in st.session_state:
    st.session_state.app_started = False

if not st.session_state.app_started:
    st.markdown(
        """
        <div style="text-align:center;">
            <h1 style='color:#4A90E2;'>🎓 Student Marks Analyzer</h1>
            <p style='font-size:18px;'>Loading your analysis environment...</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.spinner("Launching Application..."):
        time.sleep(2)  # loading delay for animation feel
    st.session_state.app_started = True
    st.rerun()

# ------------------- MAIN HEADER -------------------
st.markdown("<h1 style='text-align:center; color:#4A90E2;'>🎓 Student Marks Analyzer</h1>", unsafe_allow_html=True)
st.write("Analyze student performance, visualize insights, and generate detailed PDF reports with top and bottom performers.")

# ------------------- HELPER FUNCTIONS -------------------

def assign_grade(avg):
    if avg >= 90:
        return 'A+'
    elif avg >= 80:
        return 'A'
    elif avg >= 70:
        return 'B'
    elif avg >= 60:
        return 'C'
    else:
        return 'D'

def generate_pdf(df, subject_avg, class_avg, grade_counts, top_students, bottom_students):
    """Generate PDF report with all students"""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, "Student Marks Analysis Report", ln=True, align="C")
    pdf.ln(8)

    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"Class Average: {class_avg:.2f}", ln=True)

    pdf.ln(5)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "Subject-wise Averages:", ln=True)
    pdf.set_font("Arial", size=11)
    for index, row in subject_avg.iterrows():
        pdf.cell(0, 8, f"{row['Subject']}: {row['Average Marks']:.2f}", ln=True)

    pdf.ln(8)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "Top 3 Students:", ln=True)
    pdf.set_font("Arial", size=11)
    for index, row in top_students.iterrows():
        pdf.cell(0, 8, f"{row['Name']} - Avg: {row['Average']:.2f}, Grade: {row['Grade']}", ln=True)

    pdf.ln(8)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "Bottom 3 Students:", ln=True)
    pdf.set_font("Arial", size=11)
    for index, row in bottom_students.iterrows():
        pdf.cell(0, 8, f"{row['Name']} - Avg: {row['Average']:.2f}, Grade: {row['Grade']}", ln=True)

    pdf.ln(8)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "Grade Distribution:", ln=True)
    pdf.set_font("Arial", size=11)
    for index, row in grade_counts.iterrows():
        pdf.cell(0, 8, f"{row['Grade']}: {row['Count']}", ln=True)

    pdf.ln(10)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, "All Students:", ln=True)
    pdf.set_font("Arial", size=10)
    for index, row in df.iterrows():
        pdf.cell(0, 7, f"{row['Name']}: {row['Average']:.2f} ({row['Grade']})", ln=True)

    if not os.path.exists("reports"):
        os.makedirs("reports")

    pdf.output("reports/marks_report.pdf")
    return "reports/marks_report.pdf"

# ------------------- FILE UPLOAD -------------------
uploaded_file = st.file_uploader("📁 Upload CSV File", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.subheader("📋 Preview of Uploaded Data")
    st.dataframe(df.head())

    # Ensure first column is Name and others are marks
    mark_columns = [col for col in df.columns if col != 'Name']

    # Calculate total and average
    df["Total"] = df[mark_columns].sum(axis=1)
    df["Average"] = df["Total"] / len(mark_columns)
    df["Grade"] = df["Average"].apply(assign_grade)

    # ------------------- STATS -------------------
    subject_avg = df[mark_columns].mean().reset_index()
    subject_avg.columns = ["Subject", "Average Marks"]
    class_avg = df["Average"].mean()
    grade_counts = df["Grade"].value_counts().reset_index()
    grade_counts.columns = ["Grade", "Count"]

    top_students = df.sort_values(by="Average", ascending=False).head(3)
    bottom_students = df.sort_values(by="Average", ascending=True).head(3)

    # ------------------- VISUALIZATION -------------------
    st.markdown("### 📊 Subject-wise Average Marks")
    fig1 = px.bar(subject_avg, x="Subject", y="Average Marks", color="Average Marks", text_auto=True, range_y=[0, 100])
    st.plotly_chart(fig1, use_container_width=True)

    st.markdown("### 🏅 Grade Distribution")
    fig2 = px.pie(grade_counts, values="Count", names="Grade", hole=0.4)
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("### 🥇 Top 3 and 🚨 Bottom 3 Students")
    col1, col2 = st.columns(2)
    with col1:
        st.success("🏆 Top Performers")
        st.table(top_students[["Name", "Average", "Grade"]])
    with col2:
        st.error("⚠️ Students Needing Improvement")
        st.table(bottom_students[["Name", "Average", "Grade"]])

    st.metric("🏫 Class Average", f"{class_avg:.2f}")

    # ------------------- DOWNLOAD PDF REPORT -------------------
    if st.button("📄 Generate and Download PDF Report"):
        with st.spinner("Generating report..."):
            time.sleep(1.5)
            pdf_path = generate_pdf(df, subject_avg, class_avg, grade_counts, top_students, bottom_students)
        with open(pdf_path, "rb") as f:
            st.download_button(
                label="⬇️ Download PDF Report",
                data=f,
                file_name="Student_Marks_Report.pdf",
                mime="application/pdf"
            )

else:
    st.info("Please upload a CSV file to start the analysis.")
