from __future__ import annotations

import json
import sys
import tempfile
from dataclasses import asdict
from pathlib import Path

import altair as alt
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from grade_analyzer.grading import build_student_report, summarize_class
from grade_analyzer.io_handler import load_reports_from_csv
from grade_analyzer.models import SubjectScore

st.set_page_config(page_title="Student Grade Analyzer", layout="wide")
st.title("🎓 Student Grade Analyzer")
st.caption("Upload a CSV or enter marks manually to calculate weighted grades and class KPIs.")

if "manual_rows" not in st.session_state:
    st.session_state.manual_rows = []

mode = st.radio("Input Mode", ["Manual Entry", "CSV Upload"], horizontal=True)

reports = []

if mode == "Manual Entry":
    with st.form("manual_entry_form", clear_on_submit=True):
        c1, c2, c3, c4, c5 = st.columns([1.2, 1.8, 1.8, 1.0, 1.0])
        student_id = c1.text_input("Student ID", placeholder="S001")
        name = c2.text_input("Student Name", placeholder="Kasun Perera")
        subject = c3.text_input("Subject", placeholder="Python")
        score = c4.number_input("Score", min_value=0.0, max_value=100.0, value=80.0, step=0.5)
        weight = c5.number_input("Weight", min_value=0.1, value=1.0, step=0.5)
        submitted = st.form_submit_button("Add Entry")

    if submitted:
        if student_id.strip() and name.strip() and subject.strip():
            st.session_state.manual_rows.append(
                {
                    "student_id": student_id.strip(),
                    "name": name.strip(),
                    "subject": subject.strip(),
                    "score": float(score),
                    "weight": float(weight),
                }
            )
            st.success("Entry added.")
        else:
            st.warning("Student ID, Name, and Subject are required.")

    if st.session_state.manual_rows:
        st.subheader("Entered Marks")
        st.dataframe(st.session_state.manual_rows, use_container_width=True)

        col_a, _ = st.columns([1, 5])
        if col_a.button("Clear Entries"):
            st.session_state.manual_rows = []
            st.rerun()

        grouped: dict[tuple[str, str], list[SubjectScore]] = {}
        for row in st.session_state.manual_rows:
            key = (row["student_id"], row["name"])
            grouped.setdefault(key, []).append(
                SubjectScore(
                    subject=row["subject"],
                    score=row["score"],
                    weight=row["weight"],
                )
            )
        reports = [
            build_student_report(sid, sname, scores)
            for (sid, sname), scores in grouped.items()
        ]
else:
    uploaded_file = st.file_uploader("Upload Student CSV", type=["csv"])
    if uploaded_file is not None:
        tmp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
                tmp.write(uploaded_file.getvalue())
                tmp_path = Path(tmp.name)
            reports = load_reports_from_csv(tmp_path)
        finally:
            if tmp_path is not None and tmp_path.exists():
                tmp_path.unlink(missing_ok=True)

if reports:
    summary = summarize_class(reports)
    st.divider()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Students", summary.total_students)
    col2.metric("Class Average", f"{summary.class_average:.2f}%")
    col3.metric("Pass Rate", f"{summary.pass_rate:.2f}%")
    col4.metric("Top Performer", summary.top_performer or "N/A")

    if summary.grade_distribution:
        st.subheader("Grade Distribution")
        dist_rows = [
            {"Grade": grade, "Students": count}
            for grade, count in summary.grade_distribution.items()
        ]
        max_students = max(r["Students"] for r in dist_rows)

        bars = (
            alt.Chart(alt.Data(values=dist_rows))
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4, color="#4DA3FF")
            .encode(
                x=alt.X(
                    "Grade:N",
                    sort=["A", "B", "C", "D", "F"],
                    axis=alt.Axis(labelAngle=0, title="Grade"),
                ),
                y=alt.Y(
                    "Students:Q",
                    scale=alt.Scale(domain=[0, max_students + 1]),
                    axis=alt.Axis(tickMinStep=1, format="d", title="Students"),
                ),
                tooltip=["Grade:N", "Students:Q"],
            )
        )

        labels = (
            alt.Chart(alt.Data(values=dist_rows))
            .mark_text(dy=-10, color="#E6EDF3", fontSize=13, fontWeight="bold")
            .encode(
                x=alt.X("Grade:N", sort=["A", "B", "C", "D", "F"]),
                y=alt.Y("Students:Q"),
                text="Students:Q",
            )
        )

        chart = (
            (bars + labels)
            .properties(height=280)
            .configure(background="transparent")
            .configure_view(strokeOpacity=0, fill="transparent")
        )

        st.altair_chart(chart, use_container_width=True)
        st.caption(
            "Counts: "
            + ", ".join(f"{r['Grade']}: {r['Students']}" for r in dist_rows)
        )

    st.subheader("Individual Student Reports")
    table_data = [
        {
            "ID": r.student_id,
            "Name": r.name,
            "Weighted Avg (%)": r.weighted_average,
            "Grade": r.grade,
            "Status": r.status.value,
        }
        for r in reports
    ]
    st.dataframe(table_data, use_container_width=True)

    json_bytes = json.dumps([asdict(r) for r in reports], indent=2).encode("utf-8")
    st.download_button(
        label="⬇️ Download JSON Report",
        data=json_bytes,
        file_name="grade_report.json",
        mime="application/json",
    )