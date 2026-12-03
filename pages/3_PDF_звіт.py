import streamlit as st
from pathlib import Path
from storage import load_Hello
from deadlines import is_overdue
from printer import generate_pdf, get_task_status
st.set_page_config(page_title="TaskHub — PDF-звіт", layout="wide")
st.title("Створення PDF-звіту")
st.write("На цій сторінці можна сформувати PDF-документ зі списком завдань, дедлайнами та їхніми статусами.")
tasks = load_Hello()
total = len(tasks)
completed = sum(task.get("completed", False) for task in tasks)
overdue = sum(is_overdue(task) for task in tasks)
active = total - completed - overdue
col1, col2, col3, col4 = st.columns(4)
col1.metric("Усього завдань", total)
col2.metric("Активні", active)
col3.metric("Виконані", completed)
col4.metric("Прострочені", overdue)
st.subheader("Попередній перегляд")
if tasks:
    for task in tasks:
        status = get_task_status(task)
        st.write(f'**{task["id"]}. {task["text"]}** — {task.get("deadline") or "Без дедлайну"} — {status}')
else:
    st.info("Список завдань поки порожній.")
st.divider()
if st.button("Створити PDF-звіт", type="primary"):
    try:
        pdf_path = generate_pdf()
        st.session_state["pdf_path"] = str(pdf_path)
        st.success("PDF-звіт успішно створено!")
    except Exception as error:
        st.error(f"Не вдалося створити PDF: {error}")
if "pdf_path" in st.session_state:
    pdf_path = Path(st.session_state["pdf_path"])
    if pdf_path.exists():
        with open(pdf_path, "rb") as file:
            pdf_data = file.read()
        st.download_button(
            label="Завантажити PDF",
            data=pdf_data,
            file_name=pdf_path.name,
            mime="application/pdf"
        )