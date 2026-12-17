"""Точка входа: разбор аргументов и запуск."""
import sys

from config import DB_PATH
from db import connect
from demo import seed_demo
from menu import run_menu


def main():
    conn = connect()
    try:
        if "--demo" in sys.argv:
            seed_demo(conn)
            print("Тестовые данные добавлены в", DB_PATH)
            return
        run_menu(conn)
    finally:
        conn.close()