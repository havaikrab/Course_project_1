import pandas as pd
from typing import TypeAlias
import logging
import os

DataFrameType: TypeAlias = pd.DataFrame

utils_logger = logging.getLogger('utils_logger')
os.makedirs('logs/', exist_ok=True)
utils_handler = logging.FileHandler("logs/utils_logs.log", mode="w", encoding="utf-8")
utils_formatter = logging.Formatter("%(asctime)s %(filename)s %(levelname)s: %(message)s")
utils_handler.setFormatter(utils_formatter)
utils_logger.addHandler(utils_handler)
utils_logger.setLevel(logging.DEBUG)

def excel_file_opener(path_to_file: str) -> DataFrameType:
    """Принимает строку, содержащую путь к открываемому файлу, возвращает объект Data"""

    utils_logger.info(f'Попытка открытия файла {path_to_file}')
    try:
        operations_data = pd.read_excel(path_to_file)
        utils_logger.info('Данные успешно получены')
        return operations_data
    except Exception as exc:
        utils_logger.error(f'При открытии файла возникла ошибка {exc}')
        return pd.DataFrame()


