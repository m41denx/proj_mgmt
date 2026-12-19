"""Generate the MVP timeline from the working-hour schedule."""

import csv
from datetime import datetime, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

root = Path(__file__).parent
with (root / "schedule.csv").open() as f:
    tasks = sorted(csv.DictReader(f), key=lambda t: int(t["start_h"]))
people = [
    ("imbeer", "Алексей К.", "Бэкенд", "#2459ae", "#e1ecff"),
    ("bequidox74", "Александр Л.", "Фронтенд", "#007367", "#d9f4ed"),
    ("m41denx", "Александр Ф.", "Фулстек + DevOps", "#864416", "#ffebd4"),
]
labels = """БД|Миграции
Каркас|API
CI|Сервер
Регистрация|и сеансы
Вход и список|групп
Группы|и права
Форма|группы
Приглашения|и гостевой вход
Вход по|ссылке
Расчёт долей|и округление
Ввод|долей
Запись|расхода
Форма|расхода
Изменение и удаление|расхода
Правка|и удаление
Расчёт|балансов
Баланс|и переводы
План|переводов
Учёт|выплат
Выплаты|и события
История|операций
Проверка|API
Сквозная|проверка
Выпуск|и инструкция""".splitlines()
ink = "#152b43"
muted = "#516883"
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="2112" height="1060" viewBox="0 0 2112 1060" font-family="DejaVu Sans, sans-serif">',
    "<title>Сплит — календарь разработки MVP по исполнителям</title>",
]


def box(x, y, w, h, color, r=0):
    svg.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>'
    )


def text(x, y, s, size=16, color=ink, bold=False, anchor="start"):
    svg.append(
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(s))}</text>'
    )


box(0, 0, 2112, 1060, "#f5f8fc")
text(44, 63, "Сплит   /   Календарь разработки MVP", 36, ink, True)
text(2068, 61, "11 января — 11 февраля 2027", 26, ink, True, "end")
text(45, 102, "24 задачи    •    440 чел.-ч    •    3 разработчика", 19, muted)
text(
    2068, 102, "Пн–пт, 09:00–17:00    /    Выходные пропущены", 18, muted, False, "end"
)
box(32, 136, 2048, 508, "white", 18)
start = datetime.strptime(tasks[0]["start_2027"] + ".2027", "%d.%m %H:%M.%Y")
x0 = 268
text(52, 211, "Исполнитель", 18, muted, True)
for i in range(24):
    day = start + timedelta(days=i + 2 * (i // 5))
    x = x0 + 75 * i
    if i % 5 == 0:
        text(
            x + 10,
            170,
            f"Неделя {1 + i // 5}   /   " + ("январь" if day.month == 1 else "февраль"),
            17,
            muted,
            True,
        )
    box(x, 185, 74, 39, "#edf2f9" if i // 5 % 2 == 0 else "#e2eaf5")
    text(
        x + 37,
        211,
        ["Пн", "Вт", "Ср", "Чт", "Пт"][i % 5] + f" {day.day}",
        15,
        ink,
        i % 5 == 0,
        "middle",
    )
    box(x, 225, 2 if i % 5 == 0 else 1, 405, "#bbcadd" if i % 5 == 0 else "#e4ebf3")
for lane, (user, name, role, c, pale) in enumerate(people):
    work = [t for t in tasks if t["assignee"] == user]
    y = 239 + lane * 135
    text(52, y + 27, name, 21, ink, True)
    text(52, y + 54, "@" + user, 16, c, True)
    text(52, y + 82, role, 16, muted)
    text(52, y + 104, str(sum(int(t["hours"]) for t in work)) + " ч", 15, muted)
    left = 44 + lane * 685
    text(left, 707, name + "   /   " + role, 21, c, True)
    for k, t in enumerate(work):
        n = int(t["id"])
        a, b = int(t["start_h"]), int(t["end_h"])
        x = x0 + a * 75 / 8 + 2
        w = (b - a) * 75 / 8 - 4
        svg.append(
            f"<g><title>{n:02} · {escape(t['title'])} · {name} · {t['start_2027']} — {t['finish_2027']}</title>"
        )
        box(x, y, w, 109, pale, 7)
        box(x + 3, y, w - 6, 4, c, 2)
        text(x + w / 2, y + 28, f"{n:02}", 15, c, True, "middle")
        for line, s in enumerate(labels[n - 1].split("|")):
            text(
                x + w / 2,
                y + 52 + line * 19,
                s,
                12 if w < 80 else 15,
                ink,
                False,
                "middle",
            )
        text(x + w / 2, y + 96, f"{b - a} ч", 14, c, True, "middle")
        svg.append("</g>")
        yy = 747 + k * 31
        text(left, yy, f"{n:02}", 16, c, True)
        text(left + 39, yy, t["title"], 16)
        text(
            left + 642,
            yy,
            t["start_2027"][:5] + " – " + t["finish_2027"][:5],
            15,
            muted,
            False,
            "end",
        )
box(x0 + 190 * 75 / 8, 226, 3, 408, "#b14434")
text(2064, 666, "Выпуск 11.02 в 15:00", 16, "#a13628", True, "end")
text(
    44,
    1033,
    "Номера блоков соответствуют задачам MVP. Пустые интервалы показывают свободное время разработчика.",
    16,
    muted,
)
(root / "roadmap.svg").write_text("\n".join(svg + ["</svg>"]) + "\n")
