# services/google_sheets.py

from google.oauth2 import service_account
from googleapiclient.discovery import build
from typing import List, Dict

# ================================
# CONFIG
# ================================
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
SERVICE_ACCOUNT_FILE = "credentials/google_service_account.json"

SPREADSHEET_ID = "1MCNJwHFrfiCM4qyMbXXdXf6GFELAcp7YHw30tw9d6r0"


# ================================
# CLIENT
# ================================
def get_sheets_service():
    credentials = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE,
        scopes=SCOPES,
    )

    service = build("sheets", "v4", credentials=credentials)
    return service


# ================================
# READ SHEET AS LIST OF DICTS
# ================================
def read_sheet(sheet_name: str) -> List[Dict]:
    """
    Reads a Google Sheet and returns list of dicts
    (first row = header)
    """
    service = get_sheets_service()

    result = (
        service.spreadsheets()
        .values()
        .get(
            spreadsheetId=SPREADSHEET_ID,
            range=sheet_name,
        )
        .execute()
    )

    values = result.get("values", [])

    if not values:
        return []

    headers = values[0]
    rows = values[1:]

    data = []
    for row in rows:
        item = {}
        for i, header in enumerate(headers):
            item[header] = row[i] if i < len(row) else ""
        data.append(item)

    return data


# ================================
# HELPERS
# ================================
def get_holidays() -> List[Dict]:
    return read_sheet("2026_Holidays")


def get_salary_details() -> List[Dict]:
    return read_sheet("Salary Details")
