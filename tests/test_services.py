import json
from typing import TypeAlias

import pandas as pd
import pytest

from src import services


DataFrameType: TypeAlias = pd.DataFrame


def test_services_logger_decorator() -> None:
    @services.services_logger_decorator
    def some_func(name: str) -> list:
        return list(name)

    assert some_func("Иван") == ["И", "в", "а", "н"]


def test_services_logger_decorator_error() -> None:
    @services.services_logger_decorator
    def error_func() -> None:
        raise TypeError

    assert error_func() == "Ошибка обработки"


def test_profitable_cashback(category_cashback_data: DataFrameType) -> None:
    assert services.profitable_cashback(category_cashback_data, 2022, 12) == json.dumps(
        {"Лечение": 33.0, "Развлечения": 5.0}, indent=4, ensure_ascii=False
    )


def test_profitable_cashback_invalid_data_type(invalid_data: DataFrameType) -> None:
    with pytest.raises(KeyError):
        assert services.profitable_cashback(invalid_data, 2026, 1)


def test_profitable_cashback_no_key(data_invalid_keys: DataFrameType) -> None:
    with pytest.raises(KeyError):
        assert services.profitable_cashback(data_invalid_keys, 2025, 2)
