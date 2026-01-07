from src import views
import datetime
import logging
import os

main_logger = logging.getLogger("main_logger")
os.makedirs("logs/", exist_ok=True)
main_handler = logging.FileHandler("logs/main_logs.log", mode="w", encoding="utf-8")
main_formatter = logging.Formatter("%(asctime)s %(filename)s %(levelname)s: %(message)s")
main_handler.setFormatter(main_formatter)
main_logger.addHandler(main_handler)
main_logger.setLevel(logging.WARNING)

if __name__ == '__main__':
    print(views.main_page(str(datetime.datetime.now())[:19]))