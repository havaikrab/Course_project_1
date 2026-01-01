import pytest
from src import utils
from unittest.mock import patch
import pandas as pd



some_data_frame = pd.DataFrame({'numbers': ['1', '2', '3'], 'letters': ['a', 'b', 'c']})

def test_excel_file_opener_file_not_found(wrong_path_to_file):
    assert utils.excel_file_opener(wrong_path_to_file).to_dict() == {}


@patch('pandas.read_excel')
def test_excel_file_opener(mock_reader):
    mock_reader.return_value = some_data_frame
    data = utils.excel_file_opener('path_to_some_file')

    assert list(data.loc[:,'numbers']) == ['1', '2', '3']
    assert list(data.columns) == ['numbers', 'letters']
    mock_reader.assert_called_once_with('path_to_some_file')
