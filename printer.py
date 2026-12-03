from datetime import datetime
from pathlib import Path
import json
import pandas as pd
import qrcode
from fpdf import FPDF
from storage import load_Hello
from deadlines import is_overdue
BASE_DIR = Path(__file__).resolve().parent
REPORTS_DIR = BASE_DIR / "reports"
def get_task_status(task):
    if task.get("completed", False):
        return "Виконано"
    if is_overdue(task):
        return "Прострочено"
    return "Активне"
def get_font_paths():
    regular_font = Path("C:/Windows/Fonts/arial.ttf")
    bold_font = Path("C:/Windows/Fonts/arialbd.ttf")
    if not regular_font.exists() or not bold_font.exists():
        raise FileNotFoundError("Не знайдено шрифти Arial у папці Windows/Fonts.")
    return regular_font, bold_font
def create_dataframe(tasks):
    rows = []
    for task in tasks:
        rows.append({
            "ID": task["id"],
            "Завдання": task["text"],
            "Дедлайн": task.get("deadline") or "Не встановлено",
            "Статус": get_task_status(task)
        })
    return pd.DataFrame(rows, columns=["ID", "Завдання", "Дедлайн", "Статус"])
def generate_pdf(output_path=None):
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    tasks = load_Hello()
    dataframe = create_dataframe(tasks)
    total = len(tasks)
    completed = sum(task.get("completed", False) for task in tasks)
    overdue = sum(get_task_status(task) == "Прострочено" for task in tasks)
    active = total - completed - overdue
    now = datetime.now()
    date_text = now.strftime("%d.%m.%Y %H:%M")
    if output_path is None:
        filename = now.strftime("Звіт_TaskHub_%Y%m%d_%H%M%S.pdf")
        output_path = REPORTS_DIR / filename
    else:
        output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    qr_data = {
        "Програма": "TaskHub",
        "Дата створення": date_text,
        "Усього завдань": total,
        "Активні": active,
        "Виконані": completed,
        "Прострочені": overdue
    }
    qr_image = qrcode.make(json.dumps(qr_data, ensure_ascii=False))
    qr_path = REPORTS_DIR / "report_qr.png"
    qr_image.save(qr_path)
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    regular_font, bold_font = get_font_paths()
    pdf.add_font("TaskHubFont", style="", fname=str(regular_font))
    pdf.add_font("TaskHubFont", style="B", fname=str(bold_font))
    pdf.set_font("TaskHubFont", size=20)
    pdf.cell(0, 15, "TaskHub -Звіт завдань", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("TaskHubFont", size=11)
    pdf.cell(0, 8, f"Дата створення: {date_text}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    pdf.set_font("TaskHubFont", size=14)
    pdf.cell(0, 9, "Загальна статистика", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("TaskHubFont", size=11)
    statistics = [
        f"Усього завдань: {total}",
        f"Активних завдань: {active}",
        f"Виконаних завдань: {completed}",
        f"Прострочених завдань: {overdue}"
    ]
    for item in statistics:
        pdf.cell(0, 7, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    pdf.set_font("TaskHubFont", size=14)
    pdf.cell(0, 9, "Список завдань", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("TaskHubFont", size=9)
    with pdf.table(
        col_widths=(12, 78, 42, 48),
        borders_layout="ALL",
        line_height=8
    ) as table:
        header = table.row()
        for heading in ["ID", "Завдання", "Дедлайн", "Статус"]:
            header.cell(heading)
        for _, row in dataframe.iterrows():
            cells = table.row()
            cells.cell(str(row["ID"]))
            cells.cell(str(row["Завдання"]))
            cells.cell(str(row["Дедлайн"]))
            cells.cell(str(row["Статус"]))
    pdf.ln(8)
    pdf.set_font("TaskHubFont", size=11)
    pdf.cell(0, 8, "QR-код з інформацією про звіт:", new_x="LMARGIN", new_y="NEXT")
    pdf.image(str(qr_path), x=15, y=pdf.get_y(), w=35, h=35)
    pdf.output(str(output_path))
    return output_path