# services/attendance_parser.py

import re
from typing import List, Dict, Any


def prepare_attendance_file(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    employees = []

    current_employee = None
    current_department = ""
    detected_month = ""
    detected_year = ""

    def push_employee():
        nonlocal current_employee
        if not current_employee:
            return

        p = float(current_employee.get("presentDays", 0) or 0)
        a = float(current_employee.get("absentDays", 0) or 0)
        w = float(current_employee.get("weeklyOffDays", 0) or 0)

        current_employee["totalWorkingDays"] = p + a + w
        current_employee["month"] = detected_month
        current_employee["year"] = detected_year

        employees.append({"json": current_employee})
        current_employee = None

    for item in rows:
        values = [
            str(v).strip()
            for v in item.get("json", {}).values()
            if str(v).strip()
        ]

        if not values:
            continue

        line = " ".join(values)

        # ------------------ EXTRACT MONTH / YEAR ------------------
        if not detected_month:
            match = re.search(r"\b\d{2}-([A-Za-z]{3})-(\d{4})\b", line)
            if match:
                detected_month = match.group(1)
                detected_year = match.group(2)

        # ------------------ DEPARTMENT ------------------
        if re.match(r"^Department\s*:", line, re.IGNORECASE):
            parts = line.split(":", 1)
            current_department = parts[1].strip() if len(parts) > 1 else ""
            continue

        # ------------------ EMPLOYEE HEADER ------------------
        if re.search(r"Emp\s*Code\s*:", line, re.IGNORECASE) and re.search(
            r"Employee\s*Name", line, re.IGNORECASE
        ):
            push_employee()

            code_match = re.search(r"Emp\s*Code\s*:\s*([0-9]+)", line, re.IGNORECASE)
            name_match = re.search(
                r"Employee\s*Name\s*:\s*(.+)", line, re.IGNORECASE
            )

            current_employee = {
                "department": current_department,
                "empCode": code_match.group(1) if code_match else "",
                "empName": name_match.group(1).strip() if name_match else "",
                "totalWorkingDays": 0,
                "presentDays": 0,
                "absentDays": 0,
                "weeklyOffDays": 0,
                "holidays": 0,
                "totalWorkingHours": "",
            }
            continue

        # ------------------ TOTAL DURATION ------------------
        if re.match(r"^Total\s*Duration\s*=", line, re.IGNORECASE):
            if not current_employee:
                continue

            total_match = re.search(r"Total\s*Duration\s*=\s*([^,]+)", line, re.IGNORECASE)
            present_match = re.search(r"PresentDays\s*=\s*([\d.]+)", line, re.IGNORECASE)
            absent_match = re.search(r"AbsentDays\s*=\s*([\d.]+)", line, re.IGNORECASE)
            weekly_match = re.search(r"Weekly\s*Off\s*=\s*([\d.]+)", line, re.IGNORECASE)

            current_employee["totalWorkingHours"] = (
                total_match.group(1).strip() if total_match else ""
            )
            current_employee["presentDays"] = (
                float(present_match.group(1)) if present_match else 0
            )
            current_employee["absentDays"] = (
                float(absent_match.group(1)) if absent_match else 0
            )
            current_employee["weeklyOffDays"] = (
                float(weekly_match.group(1)) if weekly_match else 0
            )
            continue

    # ------------------ PUSH LAST EMPLOYEE ------------------
    push_employee()

    return employees
