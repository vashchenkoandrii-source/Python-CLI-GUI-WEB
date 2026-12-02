import FreeSimpleGUI as sg
from storage import load_Hello, save_Hello
from tasks import (
    add_task,
    edit_task,
    delete_task,
    complete_task,
    clear_tasks
)
from deadlines import is_overdue, sort_tasks, validate_deadline
displayed_tasks = []
def get_tasks():
    return sort_tasks(load_Hello())
def format_task(task):
    if task["completed"]:
        status = "Виконано"
    elif is_overdue(task):
        status = "Прострочено"
    else:
        status = "Активне"
    deadline = task["deadline"] or "Не встановлено"
    return (
        f'[{task["id"]}] {task["text"]} | '
        f'Дедлайн: {deadline} | {status}'
    )
def refresh(window):
    global displayed_tasks
    displayed_tasks = get_tasks()
    window["-LIST-"].update(
        values=[format_task(task) for task in displayed_tasks]
    )
    completed = sum(task["completed"] for task in displayed_tasks)
    overdue = sum(is_overdue(task) for task in displayed_tasks)
    window["-COUNT-"].update(
        f"Усього: {len(displayed_tasks)} | "
        f"Виконано: {completed} | "
        f"Прострочено: {overdue}"
    )
def get_selected_task(window):
    selected = window["-LIST-"].get_indexes()
    if not selected:
        raise ValueError("Спочатку виберіть завдання.")
    index = selected[0]
    if index >= len(displayed_tasks):
        raise ValueError("Завдання не знайдено.")
    return displayed_tasks[index]
def show_error(message):
    sg.popup_error(message, title="Помилка")
def add_new_task(window, values):
    text = values["-INPUT-"].strip()
    deadline = values["-DATE-"].strip()
    if not text:
        raise ValueError("Введіть назву завдання.")
    if deadline:
        deadline = validate_deadline(deadline)
    add_task(text, deadline)
    window["-INPUT-"].update("")
    window["-DATE-"].update("")
    refresh(window)
    sg.popup("Завдання успішно додано.")
def edit_selected_task(window):
    task = get_selected_task(window)
    new_text = sg.popup_get_text(
        "Нова назва завдання:",
        default_text=task["text"]
    )
    if new_text is None:
        return
    new_deadline = sg.popup_get_text(
        "Новий дедлайн (ДД.ММ.РРРР).\n"
        "Залиште поле порожнім, щоб прибрати дедлайн:",
        default_text=task["deadline"] or ""
    )
    if new_deadline is None:
        return
    new_deadline = new_deadline.strip()
    if new_deadline:
        new_deadline = validate_deadline(new_deadline)
    edit_task(
        task["id"],
        new_text,
        new_deadline,
        clear_deadline=not bool(new_deadline)
    )
    refresh(window)
    sg.popup("Завдання успішно відредаговано.")
def toggle_completed(window):
    task = get_selected_task(window)
    if not task["completed"]:
        complete_task(task["id"])
        message = "Завдання позначено як виконане."
    else:
        tasks = load_Hello()
        for item in tasks:
            if item["id"] == task["id"]:
                item["completed"] = False
                break
        save_Hello(tasks)
        message = "Завдання повернуто до активних."
    refresh(window)
    sg.popup(message)
def delete_selected_task(window):
    task = get_selected_task(window)
    answer = sg.popup_yes_no(
        f'Видалити завдання "{task["text"]}"?',
        title="Підтвердження"
    )
    if answer == "Yes":
        delete_task(task["id"])
        refresh(window)
def clear_all_tasks(window):
    tasks = load_Hello()
    if not tasks:
        show_error("Список завдань порожній.")
        return
    answer = sg.popup_yes_no(
        "Ви дійсно хочете видалити всі завдання?",
        title="Підтвердження"
    )
    if answer == "Yes":
        clear_tasks()
        refresh(window)
def show_statistics():
    tasks = load_Hello()
    total = len(tasks)
    completed = sum(task["completed"] for task in tasks)
    active = total - completed
    overdue = sum(is_overdue(task) for task in tasks)
    sg.popup(
        f"Усього завдань: {total}\n"
        f"Активних завдань: {active}\n"
        f"Виконаних завдань: {completed}\n"
        f"Прострочених завдань: {overdue}",
        title="Статистика"
    )
def show_overdue(window):
    global displayed_tasks
    displayed_tasks = [
        task for task in get_tasks()
        if is_overdue(task)
    ]
    window["-LIST-"].update(
        values=[format_task(task) for task in displayed_tasks]
    )
def main():
    sg.theme("LightBlue3")
    layout = [
        [
            sg.Text(
                "TASKHUB",
                font=("Arial", 24, "bold"),
                justification="center",
                expand_x=True
            )
        ],
        [
            sg.Text(
                "Менеджер завдань",
                justification="center",
                expand_x=True
            )
        ],
        [sg.HorizontalSeparator()],
        [sg.Text("Нове завдання:")],
        [
            sg.Input(
                key="-INPUT-",
                expand_x=True
            )
        ],
        [sg.Text("Дедлайн:")],
        [
            sg.Input(
                key="-DATE-",
                size=(25, 1),
                readonly=True
            ),
            sg.CalendarButton(
                "Обрати дату",
                target="-DATE-",
                format="%d.%m.%Y",
                key="-CALENDAR-"
            )
        ],
        [
            sg.Button("Додати", key="-ADD-"),
            sg.Button("Редагувати", key="-EDIT-"),
            sg.Button("Виконано / Повернути", key="-COMPLETE-")
        ],
        [
            sg.Text(
                "Список завдань:",
                font=("Arial", 12, "bold")
            )
        ],
        [
            sg.Listbox(
                values=[],
                key="-LIST-",
                size=(85, 15),
                select_mode=sg.LISTBOX_SELECT_MODE_SINGLE,
                expand_x=True,
                expand_y=True
            )
        ],
        [
            sg.Text(
                "",
                key="-COUNT-",
                font=("Arial", 10)
            )
        ],
        [sg.HorizontalSeparator()],
        [
            sg.Button("Видалити", key="-DELETE-"),
            sg.Button("Прострочені", key="-OVERDUE-"),
            sg.Button("Показати всі", key="-ALL-"),
            sg.Button("Статистика", key="-STATS-")
        ],
        [
            sg.Button("Очистити список", key="-CLEAR-"),
            sg.Button("Оновити", key="-REFRESH-"),
            sg.Button("Вихід", key="-EXIT-")
        ]
    ]
    window = sg.Window(
        "TaskHub — Менеджер завдань",
        layout,
        size=(850, 650),
        resizable=True,
        finalize=True
    )
    refresh(window)
    while True:
        event, values = window.read()
        if event in (sg.WIN_CLOSED, "-EXIT-"):
            break
        try:
            if event == "-ADD-":
                add_new_task(window, values)
            elif event == "-EDIT-":
                edit_selected_task(window)
            elif event == "-COMPLETE-":
                toggle_completed(window)
            elif event == "-DELETE-":
                delete_selected_task(window)
            elif event == "-CLEAR-":
                clear_all_tasks(window)
            elif event == "-OVERDUE-":
                show_overdue(window)
            elif event in ("-ALL-", "-REFRESH-"):
                refresh(window)
            elif event == "-STATS-":
                show_statistics()
        except (ValueError, OSError) as error:
            show_error(str(error))
    window.close()
if __name__ == "__main__":
    main()