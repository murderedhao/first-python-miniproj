"""Генерация тестовых данных."""
import random

from config import COMPONENTS
from db import add_discipline, add_group, add_student, set_score


def seed_demo(conn):
    rnd = random.Random(42)
    groups = {n: add_group(conn, n) for n in ("ПИ-21", "ПИ-22")}
    people = {
        "ПИ-21": ["Иванов Иван Сергеевич", "Петрова Анна Олеговна", "Сидоров Алексей Николаевич",
                  "Кузнецова Мария Игоревна", "Морозов Павел Андреевич"],
        "ПИ-22": ["Волков Дмитрий Викторович", "Беляева Елена Павловна", "Орлов Артём Сергеевич",
                  "Смирнова Ольга Дмитриевна", "Лебедев Кирилл Алексеевич"],
    }
    disciplines = [add_discipline(conn, n) for n in
                   ("Проектная деятельность в ИТ", "Программирование на платформе 1С", "Базы данных")]
    for grp, names in people.items():
        for fio in names:
            sid = add_student(conn, fio, groups[grp])
            skill = rnd.uniform(0.35, 1.0)  # условный уровень студента
            for did in disciplines:
                for code, _, mx in COMPONENTS:
                    pts = round(min(mx, max(0, mx * skill + rnd.uniform(-0.15, 0.1) * mx)), 1)
                    set_score(conn, sid, did, code, pts)