"""Текстовые отчёты и экспорт в CSV."""
import csv

from config import COMPONENTS, MAX_TOTAL, PASS_MIN
from logic import grade_for, totals


def student_report(conn, student_id):
    st = conn.execute(
        "SELECT s.full_name, g.name AS grp FROM students s JOIN groups g ON g.id = s.group_id "
        "WHERE s.id = ?", (student_id,)
    ).fetchone()
    if st is None:
        return "Студент не найден."
    lines = [f"Студент: {st['full_name']}  (группа {st['grp']})", "-" * 60]
    total_sum, count = 0.0, 0
    for d in conn.execute("SELECT id, name FROM disciplines ORDER BY name"):
        parts = {
            r["component"]: r["points"]
            for r in conn.execute(
                "SELECT component, points FROM scores WHERE student_id = ? AND discipline_id = ?",
                (student_id, d["id"]),
            )
        }
        total = sum(parts.values())
        detail = ", ".join(f"{title}: {parts.get(code, 0):g}/{mx}" for code, title, mx in COMPONENTS)
        lines.append(f"{d['name']}: {total:g}/{MAX_TOTAL} - {grade_for(total)}")
        lines.append(f"    {detail}")
        total_sum += total
        count += 1
    if count:
        lines.append("-" * 60)
        lines.append(f"Средний балл по дисциплинам: {total_sum / count:.1f}")
    return "\n".join(lines)


def format_rating(rows):
    if not rows:
        return "Нет данных."
    out = [f"{'Место':<6}{'ФИО':<32}{'Группа':<12}{'Средний балл':>12}", "-" * 62]
    out += [f"{p:<6}{fio:<32}{grp:<12}{avg:>12.1f}" for p, fio, grp, avg in rows]
    return "\n".join(out)


def format_stats(name, stats):
    if stats is None:
        return "Нет данных."
    lines = [
        f"Дисциплина: {name}",
        f"Студентов: {stats['count']}",
        f"Средний балл: {stats['mean']:.1f}   Медиана: {stats['median']:.1f}",
        f"Минимум: {stats['min']:g}   Максимум: {stats['max']:g}",
        "Распределение оценок:",
    ]
    lines += [f"    {g:<22}{n}" for g, n in stats["distribution"].items()]
    if stats["debtors"]:
        lines.append(f"Задолженности (меньше {PASS_MIN} баллов):")
        lines += [f"    {fio} ({grp}): {t:g}" for fio, grp, t in stats["debtors"]]
    else:
        lines.append("Задолженностей нет.")
    return "\n".join(lines)


def export_csv(conn, path="brs_report.csv"):
    """Выгрузка всех итоговых баллов в CSV (разделитель ';' для русского Excel)."""
    rows = totals(conn)
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Группа", "ФИО", "Дисциплина", "Сумма баллов", "Оценка"])
        for r in rows:
            w.writerow([r["group_name"], r["full_name"], r["discipline"],
                        f"{r['total']:g}", grade_for(r["total"])])
    return len(rows)