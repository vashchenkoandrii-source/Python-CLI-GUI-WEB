import argparse
import sys
import click
import typer
import core
def argparse_main():
    parser = argparse.ArgumentParser(
        description="TaskHub — керування завданнями"
    )
    subparsers = parser.add_subparsers(dest="command")
    add_parser = subparsers.add_parser("add")
    add_parser.add_argument("title")
    add_parser.add_argument("--deadline", default=None)
    subparsers.add_parser("show")
    edit_parser = subparsers.add_parser("edit")
    edit_parser.add_argument("id", type=int)
    edit_parser.add_argument("title", nargs="?")
    edit_parser.add_argument("--deadline", default=None)
    edit_parser.add_argument("--no-deadline", action="store_true")
    complete_parser = subparsers.add_parser("complete")
    complete_parser.add_argument("id", type=int)
    delete_parser = subparsers.add_parser("delete")
    delete_parser.add_argument("id", type=int)
    subparsers.add_parser("clear")
    subparsers.add_parser("clear-completed")
    subparsers.add_parser("stats")
    subparsers.add_parser("sort")
    subparsers.add_parser("backup")
    subparsers.add_parser("archive")
    subparsers.add_parser("overdue")
    args = parser.parse_args()
    try:
        if args.command == "add":
            todo = core.add_todo(args.title, args.deadline)
            print(f"Додано завдання №{todo['id']}.")
        elif args.command == "show":
            show_all()
        elif args.command == "edit":
            if args.no_deadline and args.deadline is not None:
                raise ValueError("Вибери лише один варіант дедлайну.")
            change_deadline = (
                args.deadline is not None or args.no_deadline
            )
            deadline = None if args.no_deadline else args.deadline
            if not args.title and not change_deadline:
                raise ValueError(
                    "Вкажи нову назву або новий дедлайн."
                )
            result = core.edit_todo(
                args.id,
                args.title,
                deadline,
                change_deadline
            )
            print(
                "Завдання оновлено."
                if result else "Завдання не знайдено."
            )
        elif args.command == "complete":
            result = core.complete_todo(args.id)
            print(
                "Статус змінено."
                if result else "Завдання не знайдено."
            )
        elif args.command == "delete":
            result = core.delete_todo(args.id)
            print(
                "Завдання видалено."
                if result else "Завдання не знайдено."
            )
        elif args.command == "clear":
            confirm = input("Видалити всі завдання? (так/ні): ")
            if confirm.lower() == "так":
                core.clear_todos()
                print("Список очищено.")
            else:
                print("Скасовано.")
        elif args.command == "clear-completed":
            count = core.clear_completed()
            print(f"Видалено виконаних завдань: {count}")
        elif args.command == "stats":
            show_stats()
        elif args.command == "overdue":
            show_overdue()
        elif args.command == "sort":
            core.sort_todos()
            print("Завдання відсортовано за дедлайном.")
        elif args.command == "backup":
            path = core.create_backup()
            print(f"Резервну копію створено: {path}")
        elif args.command == "archive":
            path = core.create_archive()
            print(f"Архів створено: {path}")
        else:
            parser.print_help()
    except ValueError as error:
        print(f"Помилка: {error}")
def show_all():
    todos = core.get_todos()
    if not todos:
        print("Список завдань порожній.")
        return
    for todo in todos:
        status = (
            "Виконано"
            if todo.get("completed", False)
            else "Активне"
        )
        deadline = todo.get("deadline") or "Не встановлено"
        print(
            f"{todo['id']}. {todo['title']} | "
            f"{status} | Дедлайн: {deadline}"
        )
def show_stats():
    stats = core.get_statistics()
    print("Статистика TaskHub:")
    print(f"Усього: {stats['total']}")
    print(f"Активні: {stats['active']}")
    print(f"Виконані: {stats['completed']}")
    print(f"Прострочені: {stats['overdue']}")
def show_overdue():
    todos = core.get_todos()
    overdue_todos = [
        todo for todo in todos
        if todo.get("deadline")
        and not todo.get("completed", False)
        and core.is_overdue(todo)
    ]
    if not overdue_todos:
        print("Прострочених завдань немає.")
        return
    print("Прострочені завдання:")
    for todo in overdue_todos:
        print(
            f"{todo['id']}. {todo['title']} | "
            f"Дедлайн: {todo['deadline']}"
        )
@click.group()
def click_app():
    """TaskHub — Click інтерфейс."""
    pass
@click_app.command("add")
@click.argument("title")
@click.option("--deadline", default=None)
def click_add(title, deadline):
    try:
        todo = core.add_todo(title, deadline)
        click.echo(f"Додано завдання №{todo['id']}.")
    except ValueError as error:
        click.echo(f"Помилка: {error}")
@click_app.command("show")
def click_show():
    show_all()
@click_app.command("delete")
@click.argument("task_id", type=int)
def click_delete(task_id):
    result = core.delete_todo(task_id)
    if result:
        click.echo("Завдання видалено.")
    else:
        click.echo("Завдання не знайдено.")
@click_app.command("complete")
@click.argument("task_id", type=int)
def click_complete(task_id):
    result = core.complete_todo(task_id)
    if result:
        click.echo("Статус змінено.")
    else:
        click.echo("Завдання не знайдено.")
typer_app = typer.Typer(
    help="TaskHub — Typer інтерфейс."
)
@typer_app.command("stats")
def typer_stats():
    show_stats()
@typer_app.command("overdue")
def typer_overdue():
    show_overdue()
@typer_app.command("show")
def typer_show():
    show_all()
@typer_app.command("add")
def typer_add(
    title: str,
    deadline: str = typer.Option(
        None,
        "--deadline"
    )
):
    try:
        todo = core.add_todo(title, deadline)
        typer.echo(f"Додано завдання №{todo['id']}.")
    except ValueError as error:
        typer.echo(f"Помилка: {error}")
@typer_app.command("complete")
def typer_complete(task_id: int):
    result = core.complete_todo(task_id)
    if result:
        typer.echo("Статус змінено.")
    else:
        typer.echo("Завдання не знайдено.")
@typer_app.command("delete")
def typer_delete(task_id: int):
    result = core.delete_todo(task_id)
    if result:
        typer.echo("Завдання видалено.")
    else:
        typer.echo("Завдання не знайдено.")
@typer_app.command("clear")
def typer_clear():
    confirm = typer.confirm("Видалити всі завдання?")
    if confirm:
        core.clear_todos()
        typer.echo("Список очищено.")
    else:
        typer.echo("Скасовано.")
def main():
    if len(sys.argv) > 1:
        if sys.argv[1] == "click":
            sys.argv.pop(1)
            click_app()
            return
        elif sys.argv[1] == "typer":
            sys.argv.pop(1)
            typer_app()
            return
    argparse_main()
if __name__ == "__main__":
    main()