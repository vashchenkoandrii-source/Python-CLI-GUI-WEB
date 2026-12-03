import argparse
import click
import typer
import sys
from tasks import add_task, show_tasks, edit_task, complete_task, delete_task, clear_tasks, show_stats
from printer import generate_pdf
def print_report():
    try:
        path = generate_pdf()
        print(f"PDF-звіт успішно створено: {path}")
    except Exception as error:
        print(f"Помилка створення PDF: {error}")
def run_argparse():
    parser = argparse.ArgumentParser(description="TaskHub — менеджер завдань")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("show")
    subparsers.add_parser("print")
    subparsers.add_parser("stats")
    subparsers.add_parser("clear")
    add_parser = subparsers.add_parser("add")
    add_parser.add_argument("text")
    add_parser.add_argument("--deadline")
    complete_parser = subparsers.add_parser("complete")
    complete_parser.add_argument("id", type=int)
    delete_parser = subparsers.add_parser("delete")
    delete_parser.add_argument("id", type=int)
    args = parser.parse_args()
    try:
        if args.command == "show":
            show_tasks()
        elif args.command == "print":
            print_report()
        elif args.command == "stats":
            show_stats()
        elif args.command == "clear":
            clear_tasks()
        elif args.command == "add":
            add_task(args.text, args.deadline)
        elif args.command == "complete":
            complete_task(args.id)
        elif args.command == "delete":
            delete_task(args.id)
        else:
            parser.print_help()
    except (ValueError, OSError) as error:
        print(f"Помилка: {error}")
@click.group()
def click_app():
    pass
@click.command("print")
def click_print():
    print_report()
@click.command("show")
def click_show():
    show_tasks()
@click.command("add")
@click.argument("text")
@click.option("--deadline", default=None)
def click_add(text, deadline):
    add_task(text, deadline)
click_app.add_command(click_print)
click_app.add_command(click_show)
click_app.add_command(click_add)
typer_app = typer.Typer(help="TaskHub — менеджер завдань")
@typer_app.command("print")
def typer_print():
    print_report()
@typer_app.command("show")
def typer_show():
    show_tasks()
@typer_app.command("add")
def typer_add(text: str, deadline: str = typer.Option(None, help="Дедлайн у форматі ДД.ММ.РРРР")):
    add_task(text, deadline)
def run_repl():
    print("TaskHub — інтерактивний режим")
    print("Доступні команди: show, print, stats, add, complete, delete, exit")
    while True:
        command = input("\nTaskHub> ").strip()
        if command == "exit":
            print("Роботу завершено.")
            break
        elif command == "show":
            show_tasks()
        elif command == "print":
            print_report()
        elif command == "stats":
            show_stats()
        elif command.startswith("add "):
            try:
                add_task(command[4:].strip())
            except ValueError as error:
                print(error)
        elif command.startswith("complete "):
            try:
                complete_task(int(command.split()[1]))
            except (ValueError, IndexError):
                print("Неправильний ID завдання.")
        elif command.startswith("delete "):
            try:
                delete_task(int(command.split()[1]))
            except (ValueError, IndexError):
                print("Неправильний ID завдання.")
        else:
            print("Невідома команда.")
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "click":
        click_app.main(args=sys.argv[2:])
    elif len(sys.argv) > 1 and sys.argv[1] == "typer":
        typer_app(args=sys.argv[2:])
    elif len(sys.argv) > 1 and sys.argv[1] == "repl":
        run_repl()
    else:
        run_argparse()