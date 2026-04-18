import pandas as pd

from yf_cli.formatters import print_csv, print_json, print_table


def _sample_df():
    return pd.DataFrame(
        {"Open": [150.0, 151.0], "Close": [152.0, 153.0], "Volume": [1000000, 2000000]},
        index=["2024-01-01", "2024-01-02"],
    )


def test_print_table_empty(capsys):
    print_table(pd.DataFrame())
    # empty df goes to stderr — no crash is the assertion


def test_print_table_renders(capsys):
    print_table(_sample_df(), title="Test")
    # rich writes to its own console; just verify no exception raised


def test_print_json_dataframe(capsys):
    print_json(_sample_df())


def test_print_json_dict(capsys):
    print_json({"key": "value", "number": 42})


def test_print_csv_writes(capsys):
    print_csv(_sample_df())
    captured = capsys.readouterr()
    assert "Open" in captured.out
    assert "2024-01-01" in captured.out


def test_print_csv_empty(capsys):
    print_csv(pd.DataFrame())
