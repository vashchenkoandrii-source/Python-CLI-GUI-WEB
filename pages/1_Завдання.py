import streamlit as st
import core
st.title("Мої завдання")
st.write("Додавання, редагування та керування завданнями.")
st.divider()
st.subheader("Нове завдання")
with st.form("add_form"):
    title = st.text_input("Назва завдання")
    deadline = st.text_input(
        "Дедлайн",
        placeholder="ДД.ММ.РРРР"
    )
    submitted = st.form_submit_button("Додати")
    if submitted:
        try:
            core.add_todo(
                title,
                deadline.strip() or None
            )
            st.success("Завдання додано.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))
st.divider()
filter_option = st.selectbox(
    "Показати:",
    [
        "Усі",
        "Активні",
        "Виконані",
        "Прострочені"
    ]
)
todos = core.get_todos()
if filter_option == "Активні":
    todos = [
        todo for todo in todos
        if not todo["completed"]
    ]
elif filter_option == "Виконані":
    todos = [
        todo for todo in todos
        if todo["completed"]
    ]
elif filter_option == "Прострочені":
    todos = [
        todo for todo in todos
        if core.is_overdue(todo)
    ]
st.subheader("Список завдань")
if not todos:
    st.info("Завдань не знайдено.")
else:
    for todo in todos:
        with st.container(border=True):
            col1, col2 = st.columns([4, 1])
            with col1:
                if todo["completed"]:
                    st.markdown(f"~~{todo['title']}~~")
                    st.success("Виконано")
                elif core.is_overdue(todo):
                    st.error("Прострочено")
                    st.write(todo["title"])
                else:
                    st.write(todo["title"])
                    st.info("Активне")
                st.caption(
                    f"Дедлайн: {todo.get('deadline') or 'Не встановлено'}"
                )
                st.caption(
                    f"Створено: {todo.get('created_at', '—')}"
                )
            with col2:
                button_text = (
                    "Повернути"
                    if todo["completed"]
                    else "Виконано"
                )
                if st.button(
                    button_text,
                    key=f"complete_{todo['id']}"
                ):
                    core.complete_todo(todo["id"])
                    st.rerun()
            with st.expander("Редагувати"):
                with st.form(f"edit_{todo['id']}"):
                    new_title = st.text_input(
                        "Назва",
                        value=todo["title"]
                    )
                    new_deadline = st.text_input(
                        "Дедлайн",
                        value=todo.get("deadline") or "",
                        placeholder="ДД.ММ.РРРР"
                    )
                    save = st.form_submit_button("Зберегти")
                    if save:
                        try:
                            core.edit_todo(
                                todo["id"],
                                new_title,
                                new_deadline.strip() or None,
                                True
                            )
                            st.success("Зміни збережено.")
                            st.rerun()
                        except ValueError as error:
                            st.error(str(error))
            if st.button(
                "Видалити",
                key=f"delete_{todo['id']}"
            ):
                core.delete_todo(todo["id"])
                st.rerun()
st.divider()
st.subheader("Додаткові операції")
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("Сортувати за дедлайном"):
        core.sort_todos()
        st.rerun()
with col2:
    if st.button("Видалити виконані"):
        count = core.clear_completed()
        st.success(f"Видалено: {count}")
        st.rerun()
with col3:
    if st.button("Очистити весь список"):
        st.session_state.confirm_clear = True
if st.session_state.get("confirm_clear", False):
    st.warning("Ти справді хочеш видалити всі завдання?")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Так, видалити"):
            core.clear_todos()
            st.session_state.confirm_clear = False
            st.rerun()
    with col2:
        if st.button("Скасувати"):
            st.session_state.confirm_clear = False
            st.rerun()