# services/attendance_apply.py

from typing import List, Dict, Any
from datetime import datetime
import calendar


MONTH_MAP = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4,
    "May": 5, "Jun": 6, "Jul": 7, "Aug": 8,
    "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12
}


def days_in_month(month: int, year: int) -> int:
    """Equivalent of JS daysInMonth()"""
    return calendar.monthrange(year, month)[1]


def parse_date(date_str: str):
    """Parses dd-mm-yyyy"""
    try:
        dt = datetime.strptime(date_str, "%d-%m-%Y")
        return dt.day, dt.month, dt.year
    except Exception:
        return None, None, None


def apply_holidays_to_employees(
    employees: List[Dict[str, Any]],
    holiday_rows: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Equivalent of n8n 'Apply Holidays to Employees'
    """

    output = []

    for item in employees:
        emp = item.get("json", {})

        emp_month = emp.get("month")
        emp_year = int(emp.get("year", 0))

        if emp_month not in MONTH_MAP or emp_year == 0:
            continue

        emp_month_num = MONTH_MAP[emp_month]

        # ----------------------------
        # BUILD HOLIDAY SET (NON-SUNDAY)
        # ----------------------------
        holiday_set = set()

        for h in holiday_rows:
            date_str = h.get("Date")
            day_name = str(h.get("Day", "")).lower()

            if not date_str or day_name == "sunday":
                continue

            d, m, y = parse_date(date_str)
            if d and m == emp_month_num and y == emp_year:
                holiday_set.add(date_str)

        holidays_count = len(holiday_set)

        # ----------------------------
        # APPLY RULES
        # ----------------------------
        present = float(emp.get("presentDays", 0))
        weekly = float(emp.get("weeklyOffDays", 0))
        absent = float(emp.get("absentDays", 0))

        # Rule 1: Present = Present + Weekly Off
        present = present + weekly

        # Rule 2: Reduce absent by holidays
        absent = max(0, absent - holidays_count)

        # Rule 3: Total working days = calendar days
        total_working_days = days_in_month(emp_month_num, emp_year)

        output.append({
            "json": {
                "department": emp.get("department"),
                "empCode": emp.get("empCode"),
                "empName": emp.get("empName"),

                "totalWorkingDays": total_working_days,
                "presentDays": present,
                "absentDays": absent,
                "holidays": holidays_count,

                "totalWorkingHours": emp.get("totalWorkingHours"),
                "month": emp_month,
                "year": emp_year,
            }
        })

    return output
