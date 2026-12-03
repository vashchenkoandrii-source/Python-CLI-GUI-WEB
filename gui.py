import FreeSimpleGUI as sg
from storage import load_Hello
from tasks import add_task, edit_task, delete_task, complete_task
from deadlines import is_overdue, sort_tasks
from printer import generate_pdf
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
    return f'[{task["id"]}] {task["text"]} | Дедлайн: {deadline} | {status}'
def refresh(window):
    global displayed_tasks
    displayed_tasks = get_tasks()
    window["-LIST-"].update(values=[format_task(task) for task in displayed_tasks])
    completed = sum(task["completed"] for task in displayed_tasks)
    overdue = sum(is_overdue(task) for task in displayed_tasks)
    window["-COUNT-"].update(f"Усього: {len(displayed_tasks)} | Виконано: {completed} | Прострочено: {overdue}")
def get_selected_task(window):
    selected = window["-LIST-"].get_indexes()
    if not selected:
        raise ValueError("Спочатку виберіть завдання.")
    index = selected[0]
    if index >= len(displayed_tasks):
        raise ValueError("Завдання не знайдено.")
    return displayed_tasks[index]
def main():
    layout = [
        [sg.Text("TaskHub — Менеджер завдань", font=("Arial", 18))],
        [sg.Text("Назва завдання:"), sg.Input(key="-TEXT-", size=(35, 1))],
        [sg.Text("Дедлайн:"), sg.Input(key="-DATE-", size=(20, 1), readonly=True), sg.CalendarButton("Обрати дату", target="-DATE-", format="%d.%m.%Y")],
        [sg.Button("Додати", key="-ADD-"), sg.Button("Оновити список", key="-REFRESH-"), sg.Button("Створити PDF", key="-PRINT-")],
        [sg.Listbox(values=[], size=(100, 18), key="-LIST-", select_mode=sg.LISTBOX_SELECT_MODE_SINGLE)],
        [sg.Button("Позначити виконаним", key="-COMPLETE-"), sg.Button("Редагувати", key="-EDIT-"), sg.Button("Видалити", key="-DELETE-")],
        [sg.Button("Прострочені", key="-OVERDUE-"), sg.Button("Усі завдання", key="-ALL-")],
        [sg.Text("", key="-COUNT-")]
    ]
    window = sg.Window("TaskHub", layout, size=(900, 650), resizable=True, finalize=True)
    refresh(window)
    while True:
        event, values = window.read()
        if event == sg.WINDOW_CLOSED:
            break
        try:
            if event == "-ADD-":
                add_task(values["-TEXT-"], values["-DATE-"] or None)
                window["-TEXT-"].update("")
                window["-DATE-"].update("")
                refresh(window)
            elif event in ("-REFRESH-", "-ALL-"):
                refresh(window)
            elif event == "-PRINT-":
                path = generate_pdf()
                sg.popup("PDF-звіт успішно створено!", f"Файл: {path}")
            elif event == "-COMPLETE-":
                task = get_selected_task(window)
                complete_task(task["id"])
                refresh(window)
            elif event == "-DELETE-":
                task = get_selected_task(window)
                if sg.popup_yes_no("Видалити вибране завдання?") == "Yes":
                    delete_task(task["id"])
                refresh(window)
            elif event == "-EDIT-":
                task = get_selected_task(window)
                new_text = sg.popup_get_text("Нова назва завдання:", default_text=task["text"])
                if new_text is not None:
                    new_date = sg.popup_get_text("Новий дедлайн ДД.ММ.РРРР. Залиште порожнім, щоб прибрати:", default_text=task["deadline"] or "")
                    if new_date is not None:
                        edit_task(task["id"], text=new_text, deadline=new_date or None, clear_deadline=(new_date == ""))
                refresh(window)
            elif event == "-OVERDUE-":
                global displayed_tasks
                displayed_tasks = [task for task in get_tasks() if is_overdue(task)]
                window["-LIST-"].update(values=[format_task(task) for task in displayed_tasks])
        except Exception as error:
            sg.popup_error(f"Помилка: {error}")
    window.close()
if __name__ == "__main__":
    main()