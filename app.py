import streamlit as st
from storage import load_Hello, save_Hello
from tasks import (
    add_task,
    edit_task,
    delete_task,
    complete_task,
    clear_tasks
)
from deadlines import (
    validate_deadline,
    is_overdue,
    sort_tasks
)
st.set_page_config(
    page_title="Web TaskHub",
    page_icon="📋",
    layout="wide"
)
st.title("Web TaskHub")
st.subheader(
    "Вебзастосунок для керування завданнями"
)
st.write(
    "Створюйте завдання, встановлюйте дедлайни, "
    "контролюйте виконання та переглядайте статистику."
)
todos = sort_tasks(load_Hello())
total = len(todos)
completed = sum(
    task["completed"] for task in todos
)
active = total - completed
overdue = sum(
    is_overdue(task) for task in todos
)
st.divider()
st.subheader("Статистика завдань")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Усього", total)
col2.metric("Активні", active)
col3.metric("Виконані", completed)
col4.metric("Прострочені", overdue)
st.divider()
st.subheader("Прогрес виконання")
if total > 0:
    progress = completed / total
    st.progress(progress)
    st.write(
        f"Виконано {completed} із {total} завдань "
        f"({progress * 100:.1f}%)"
    )
else:
    st.info("Поки що немає завдань.")
st.divider()
st.subheader("Додати нове завдання")
with st.form("add_task_form"):
    new_title = st.text_input(
        "Назва завдання"
    )
    new_deadline = st.text_input(
        "Дедлайн (ДД.ММ.РРРР)",
        placeholder="15.12.2026"
    )
    submitted = st.form_submit_button(
        "Додати завдання"
    )
    if submitted:
        try:
            if not new_title.strip():
                raise ValueError(
                    "Назва завдання не може бути порожньою."
                )
            deadline = (
                validate_deadline(new_deadline)
                if new_deadline.strip()
                else None
            )
            add_task(new_title, deadline)
            st.success("Завдання успішно додано.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))
st.divider()
st.subheader("Список завдань")
filter_option = st.selectbox(
    "Фільтр завдань",
    [
        "Усі завдання",
        "Активні",
        "Виконані",
        "Прострочені"
    ]
)
if filter_option == "Активні":
    filtered_todos = [
        task for task in todos
        if not task["completed"]
        and not is_overdue(task)
    ]
elif filter_option == "Виконані":
    filtered_todos = [
        task for task in todos
        if task["completed"]
    ]
elif filter_option == "Прострочені":
    filtered_todos = [
        task for task in todos
        if is_overdue(task)
    ]
else:
    filtered_todos = todos
if not filtered_todos:
    st.info("Завдань у цій категорії немає.")
else:
    for task in filtered_todos:
        task_id = task["id"]
        title = task["text"]
        deadline = task["deadline"] or "Не встановлено"
        st.markdown("---")
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(
                f"### [{task_id}] {title}"
            )
            st.write(
                f"Дедлайн: {deadline}"
            )
            if task["completed"]:
                st.success("Виконано")
            elif is_overdue(task):
                st.error("Прострочено")
            else:
                st.info("Активне завдання")
        with col2:
            if task["completed"]:
                if st.button(
                    "Повернути",
                    key=f"return_{task_id}"
                ):
                    all_tasks = load_Hello()
                    for item in all_tasks:
                        if item["id"] == task_id:
                            item["completed"] = False
                            break
                    save_Hello(all_tasks)
                    st.rerun()
            else:
                if st.button(
                    "Виконано",
                    key=f"complete_{task_id}"
                ):
                    complete_task(task_id)
                    st.rerun()
            if st.button(
                "Видалити",
                key=f"delete_{task_id}"
            ):
                delete_task(task_id)
                st.rerun()
        with st.expander(
            f"Редагувати завдання №{task_id}"
        ):
            with st.form(
                f"edit_form_{task_id}"
            ):
                edited_title = st.text_input(
                    "Нова назва",
                    value=title
                )
                edited_deadline = st.text_input(
                    "Новий дедлайн",
                    value=task["deadline"] or "",
                    placeholder="ДД.ММ.РРРР"
                )
                save_button = st.form_submit_button(
                    "Зберегти зміни"
                )
                if save_button:
                    try:
                        if not edited_title.strip():
                            raise ValueError(
                                "Назва не може бути порожньою."
                            )
                        deadline = (
                            validate_deadline(edited_deadline)
                            if edited_deadline.strip()
                            else None
                        )
                        edit_task(
                            task_id,
                            edited_title,
                            deadline,
                            clear_deadline=not bool(deadline)
                        )
                        st.success(
                            "Зміни успішно збережено."
                        )
                        st.rerun()
                    except ValueError as error:
                        st.error(str(error))
st.divider()
st.subheader("Керування списком")
col1, col2 = st.columns(2)
with col1:
    if st.button("Видалити виконані завдання"):
        all_tasks = load_Hello()
        updated_tasks = [
            task for task in all_tasks
            if not task["completed"]
        ]
        save_Hello(updated_tasks)
        st.success("Виконані завдання видалено.")
        st.rerun()
with col2:
    if st.button("Очистити весь список"):
        st.session_state["confirm_clear"] = True
if st.session_state.get("confirm_clear", False):
    st.warning(
        "Ви дійсно хочете видалити всі завдання?"
    )
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Так, видалити все"):
            clear_tasks()
            st.session_state["confirm_clear"] = False
            st.rerun()
    with col2:
        if st.button("Скасувати"):
            st.session_state["confirm_clear"] = False
            st.rerun()
st.divider()
st.caption(
    "Web TaskHub | Лабораторна робота № 3"
)