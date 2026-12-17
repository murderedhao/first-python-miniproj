"""Интерактивное меню и вспомогательные функции выбора."""
import sqlite3

from config import COMPONENTS 
from db import add_discipline, add_group, add_student, set_score
from demo import seed_demo
from logic import discipline_stats, rating
from reports import export_csv, format_rating, format_stats, student_report

MENU = """
=== Учёт и анализ БРС студентов ===
 1. Добавить группу
 2. Добавить студента
 3. Добавить дисциплину
 4. Ввести баллы
 5. Карточка студента
 6. Рейтинг студентов
 7. Аналитика по дисциплине
 8. Экспорт отчёта в CSV
 9. Заполнить тестовыми данными
 0. Выход
"""


def pick(conn, table, label, column="name"):
    """Показать пронумерованный список записей и вернуть выбранный id."""
    rows = conn.execute(f"SELECT id, {column} FROM {table} ORDER BY {column}").fetchall()
    if not rows:
        print(f"Список «{label}» пуст.")
        return None
    for i, r in enumerate(rows, start=1):
        print(f"  {i}. {r[column]}")
    raw = input(f"{label} (номер, Enter - отмена): ").strip()
    if not raw:
        return None
    if raw.isdigit() and 1 <= int(raw) <= len(rows):
        return rows[int(raw) - 1]["id"]
    print("Неверный номер.")
    return None


def pick_optional(conn, table, label, column="name"):
    """То же, но Enter означает «все» (возвращает None)."""
    rows = conn.execute(f"SELECT id, {column} FROM {table} ORDER BY {column}").fetchall()
    for i, r in enumerate(rows, start=1):
        print(f"  {i}. {r[column]}")
    raw = input(f"{label} (номер, Enter - все): ").strip()
    if raw.isdigit() and 1 <= int(raw) <= len(rows):
        return rows[int(raw) - 1]["id"]
    return None


def run_menu(conn):
    while True:
        print(MENU)
        choice = input("Выбор: ").strip()
        try:
            if choice == "1":
                add_group(conn, input("Название группы: "))
                print("Готово.")
            elif choice == "2":
                gid = pick(conn, "groups", "Группа")
                fio = input("ФИО студента: ").strip()
                if gid and fio:
                    add_student(conn, fio, gid)
                    print("Готово.")
            elif choice == "3":
                add_discipline(conn, input("Название дисциплины: "))
                print("Готово.")
            elif choice == "4":
                sid = pick(conn, "students", "Студент", "full_name")
                did = pick(conn, "disciplines", "Дисциплина") if sid else None
                if sid and did:
                    for i, (_, title, mx) in enumerate(COMPONENTS, start=1):
                        print(f"  {i}. {title} (0-{mx})")
                    num = input("Компонент (номер): ").strip()
                    if num.isdigit() and 1 <= int(num) <= len(COMPONENTS):
                        code = COMPONENTS[int(num) - 1][0]
                        set_score(conn, sid, did, code, float(input("Баллы: ").replace(",", ".")))
                        print("Сохранено.")
            elif choice == "5":
                sid = pick(conn, "students", "Студент", "full_name")
                if sid:
                    print(student_report(conn, sid))
            elif choice == "6":
                gid = pick_optional(conn, "groups", "Группа")
                did = pick_optional(conn, "disciplines", "Дисциплина")
                print(format_rating(rating(conn, gid, did)))
            elif choice == "7":
                did = pick(conn, "disciplines", "Дисциплина")
                if did:
                    gid = pick_optional(conn, "groups", "Группа")
                    name = conn.execute("SELECT name FROM disciplines WHERE id = ?", (did,)).fetchone()["name"]
                    print(format_stats(name, discipline_stats(conn, did, gid)))
            elif choice == "8":
                print(f"Выгружено строк: {export_csv(conn)} (файл brs_report.csv)")
            elif choice == "9":
                seed_demo(conn)
                print("Тестовые данные добавлены.")
            elif choice == "0":
                break
            else:
                print("Неизвестный пункт меню.")
        except ValueError as e:
            print(f"Ошибка ввода: {e}")
        except sqlite3.Error as e:
            print(f"Ошибка базы данных: {e}")