"""Бизнес-логика: расчёт итогов, рейтингов, аналитики."""
import statistics

from config import GRADE_SCALE, PASS_MIN


def grade_for(total):
    for minimum, name in GRADE_SCALE:
        if total >= minimum:
            return name
    return GRADE_SCALE[-1][1]


def totals(conn, group_id=None, discipline_id=None):
    """Суммарный балл каждого студента по каждой дисциплине (нет баллов = 0)."""
    sql = """
        SELECT s.id AS student_id, s.full_name, g.name AS group_name,
               d.id AS discipline_id, d.name AS discipline,
               COALESCE(SUM(sc.points), 0) AS total
        FROM students s
        JOIN groups g ON g.id = s.group_id
        CROSS JOIN disciplines d
        LEFT JOIN scores sc ON sc.student_id = s.id AND sc.discipline_id = d.id
        WHERE (:g IS NULL OR s.group_id = :g)
          AND (:d IS NULL OR d.id = :d)
        GROUP BY s.id, d.id
        ORDER BY g.name, s.full_name, d.name
    """
    return conn.execute(sql, {"g": group_id, "d": discipline_id}).fetchall()


def rating(conn, group_id=None, discipline_id=None):
    """Рейтинг: список (место, ФИО, группа, средний балл). Равные баллы - одно место."""
    acc = {}
    for r in totals(conn, group_id, discipline_id):
        acc.setdefault((r["student_id"], r["full_name"], r["group_name"]), []).append(r["total"])
    rows = [(fio, grp, statistics.mean(v)) for (_, fio, grp), v in acc.items()]
    rows.sort(key=lambda x: (-x[2], x[0]))
    result, place, prev = [], 0, None
    for i, (fio, grp, avg) in enumerate(rows, start=1):
        if avg != prev:
            place, prev = i, avg
        result.append((place, fio, grp, avg))
    return result


def discipline_stats(conn, discipline_id, group_id=None):
    rows = totals(conn, group_id, discipline_id)
    values = [r["total"] for r in rows]
    if not values:
        return None
    distribution = {name: 0 for _, name in GRADE_SCALE}
    for v in values:
        distribution[grade_for(v)] += 1
    return {
        "count": len(values),
        "mean": statistics.mean(values),
        "median": statistics.median(values),
        "min": min(values),
        "max": max(values),
        "distribution": distribution,
        "debtors": [(r["full_name"], r["group_name"], r["total"]) for r in rows if r["total"] < PASS_MIN],
    }