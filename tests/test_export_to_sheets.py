"""Google Sheets export, with a fake gspread client: no credentials or network."""

import gspread
import pandas as pd
import pytest

import export_to_sheets


class FakeSpreadsheet:
    def __init__(self):
        self.shared_with = []

    def share(self, email, perm_type, role):
        self.shared_with.append((email, perm_type, role))


class FakeClient:
    def __init__(self, existing):
        self.existing = existing
        self.created = None

    def open(self, name):
        if self.existing is None:
            raise gspread.SpreadsheetNotFound
        return self.existing

    def create(self, name):
        self.created = FakeSpreadsheet()
        return self.created


@pytest.fixture
def no_csv_exports(monkeypatch):
    exported = []
    monkeypatch.setattr(
        export_to_sheets,
        "export_csv_to_worksheet",
        lambda spreadsheet, csv_file, worksheet_name: exported.append(worksheet_name),
    )
    return exported


def use_client(monkeypatch, client):
    monkeypatch.setattr(export_to_sheets, "connect_to_google_sheets", lambda: client)


def test_no_email_is_hard_coded():
    source = open(export_to_sheets.__file__, encoding="utf-8").read()

    assert "@gmail.com" not in source


def test_new_sheet_is_shared_with_the_configured_email(monkeypatch, no_csv_exports):
    monkeypatch.setenv("GOOGLE_SHEET_SHARE_EMAIL", " me@example.com ")
    client = FakeClient(existing=None)
    use_client(monkeypatch, client)

    export_to_sheets.export_all_csvs_to_google_sheets()

    assert client.created.shared_with == [("me@example.com", "user", "writer")]
    assert len(no_csv_exports) == len(export_to_sheets.CSV_TO_SHEET_MAP)


@pytest.mark.parametrize("value", [None, "", "   "])
def test_new_sheet_is_not_shared_without_an_email(monkeypatch, capsys, no_csv_exports, value):
    if value is None:
        monkeypatch.delenv("GOOGLE_SHEET_SHARE_EMAIL", raising=False)
    else:
        monkeypatch.setenv("GOOGLE_SHEET_SHARE_EMAIL", value)
    client = FakeClient(existing=None)
    use_client(monkeypatch, client)

    export_to_sheets.export_all_csvs_to_google_sheets()

    assert client.created.shared_with == []
    assert "GOOGLE_SHEET_SHARE_EMAIL" in capsys.readouterr().out
    assert len(no_csv_exports) == len(export_to_sheets.CSV_TO_SHEET_MAP)


def test_existing_sheet_is_not_shared_again(monkeypatch, no_csv_exports):
    monkeypatch.setenv("GOOGLE_SHEET_SHARE_EMAIL", "me@example.com")
    existing = FakeSpreadsheet()
    client = FakeClient(existing=existing)
    use_client(monkeypatch, client)

    export_to_sheets.export_all_csvs_to_google_sheets()

    assert client.created is None
    assert existing.shared_with == []


def test_missing_csv_is_skipped(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    export_to_sheets.export_csv_to_worksheet(object(), "missing.csv", "Tab")

    assert "Skipped: missing.csv not found" in capsys.readouterr().out
