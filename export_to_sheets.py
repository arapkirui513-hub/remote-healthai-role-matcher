import os

import pandas as pd
import gspread
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials


load_dotenv()


SERVICE_ACCOUNT_FILE = "google_credentials.json"
GOOGLE_SHEET_NAME = "Remote Role Finder"

# Google account to share a newly created sheet with. A sheet created by a
# service account is only visible to that service account until shared.
SHARE_EMAIL_ENV = "GOOGLE_SHEET_SHARE_EMAIL"


SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


CSV_TO_SHEET_MAP = {
    "remote_jobs_top_priority.csv": "Top Priority",
    "remote_jobs_apply_today.csv": "Apply Today",
    "remote_jobs_multisource_shortlist.csv": "Shortlist",
    "source_count_summary.csv": "Source Summary",
    "company_intelligence_summary.csv": "Company Intelligence",
}


def connect_to_google_sheets():
    credentials = Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=SCOPES,
    )

    client = gspread.authorize(credentials)
    return client


def get_or_create_worksheet(spreadsheet, worksheet_name, rows=1000, cols=30):
    try:
        worksheet = spreadsheet.worksheet(worksheet_name)
        worksheet.clear()
        return worksheet
    except gspread.WorksheetNotFound:
        return spreadsheet.add_worksheet(
            title=worksheet_name,
            rows=rows,
            cols=cols,
        )


def export_csv_to_worksheet(spreadsheet, csv_file, worksheet_name):
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Skipped: {csv_file} not found")
        return

    df = df.fillna("")

    worksheet = get_or_create_worksheet(
        spreadsheet,
        worksheet_name,
        rows=max(len(df) + 10, 100),
        cols=max(len(df.columns) + 5, 20),
    )

    data = [df.columns.tolist()] + df.values.tolist()
    worksheet.update(data)

    print(f"Exported {csv_file} to Google Sheet tab: {worksheet_name}")


def share_new_spreadsheet(spreadsheet):
    email = os.getenv(SHARE_EMAIL_ENV, "").strip()

    if not email:
        print(
            f"Not shared: set {SHARE_EMAIL_ENV} in .env to share the new sheet "
            "with your Google account. Until then only the service account can open it."
        )
        return False

    spreadsheet.share(email, perm_type="user", role="writer")
    print(f"Shared {GOOGLE_SHEET_NAME} with {email}")
    return True


def export_all_csvs_to_google_sheets():
    client = connect_to_google_sheets()

    try:
        spreadsheet = client.open(GOOGLE_SHEET_NAME)
    except gspread.SpreadsheetNotFound:
        spreadsheet = client.create(GOOGLE_SHEET_NAME)
        print(f"Created new Google Sheet: {GOOGLE_SHEET_NAME}")
        share_new_spreadsheet(spreadsheet)

    for csv_file, worksheet_name in CSV_TO_SHEET_MAP.items():
        export_csv_to_worksheet(spreadsheet, csv_file, worksheet_name)

    print("Google Sheet export complete")


if __name__ == "__main__":
    export_all_csvs_to_google_sheets()