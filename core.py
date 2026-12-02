from datetime import datetime
import functions
def validate_deadline(deadline):
    """Перевіряє правильність дати."""
    if deadline is None or deadline == "":
        return True
    try:
        datetime.strptime(deadline, "%d.%m.%Y")
        return True
    except ValueError:
        return False
def get_todos():
    """Повертає всі завдання."""
    return functions.get_todos()
def add_todo(title, deadline=None):
    """Додає нове завдання."""
    title = title.strip()
    if not title:
        raise ValueError("Назва завдання не може бути порожньою.")
    if not validate_deadline(deadline):
        raise ValueError("Неправильний формат дати. Використовуй ДД.ММ.РРРР.")
    todos = get_todos()
    new_id = max(
        [todo["id"] for todo in todos],
        default=0
    ) + 1
    new_todo = {
        "id": new_id,
        "title": title,
        "completed": False,
        "deadline": deadline or None,
        "created_at": datetime.now().strftime("%d.%m.%Y %H:%M")
    }
    todos.append(new_todo)
    functions.write_todos(todos)
    return new_todo
def edit_todo(todo_id, new_title=None, deadline=None, change_deadline=False):
    """Редагує назву та дедлайн."""
    todos = get_todos()
    for todo in todos:
        if todo["id"] == todo_id:
            if new_title is not None:
                if not new_title.strip():
                    raise ValueError("Назва не може бути порожньою.")
                todo["title"] = new_title.strip()
            if change_deadline:
                if not validate_deadline(deadline):
                    raise ValueError("Неправильний формат дати.")
                todo["deadline"] = deadline or None
            functions.write_todos(todos)
            return True
    return False
def complete_todo(todo_id):
    """Змінює статус виконання."""
    todos = get_todos()
    for todo in todos:
        if todo["id"] == todo_id:
            todo["completed"] = not todo["completed"]
            functions.write_todos(todos)
            return True
    return False
def delete_todo(todo_id):
    """Видаляє окреме завдання."""
    todos = get_todos()
    updated = [
        todo for todo in todos
        if todo["id"] != todo_id
    ]
    if len(updated) == len(todos):
        return False
    functions.write_todos(updated)
    return True
def clear_todos():
    """Видаляє всі завдання."""
    functions.write_todos([])
def clear_completed():
    """Видаляє лише виконані завдання."""
    todos = get_todos()
    updated = [
        todo for todo in todos
        if not todo["completed"]
    ]
    deleted = len(todos) - len(updated)
    functions.write_todos(updated)
    return deleted
def get_statistics():
    """Повертає статистику."""
    todos = get_todos()
    total = len(todos)
    completed = sum(
        1 for todo in todos
        if todo["completed"]
    )
    active = total - completed
    overdue = sum(
        1 for todo in todos
        if is_overdue(todo)
    )
    return {
        "total": total,
        "active": active,
        "completed": completed,
        "overdue": overdue
    }
def is_overdue(todo):
    """Перевіряє, чи прострочене завдання."""
    if todo["completed"] or not todo.get("deadline"):
        return False
    deadline = datetime.strptime(
        todo["deadline"],
        "%d.%m.%Y"
    ).date()
    return deadline < datetime.now().date()
def sort_todos():
    """Сортує завдання за дедлайном."""
    todos = get_todos()
    todos.sort(
        key=lambda todo: (
            todo["completed"],
            datetime.strptime(
                todo["deadline"],
                "%d.%m.%Y"
            ).date()
            if todo.get("deadline")
            else datetime.max.date()
        )
    )
    functions.write_todos(todos)
    return todos
def create_backup():
    return functions.backup_todos()
def create_archive():
    return functions.make_archive()