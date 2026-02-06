# services/hr_table_generator.py

from typing import List, Dict

PF_TAX = 2000


def generate_hr_table(attendance_data: List[Dict], salaries: List[Dict]) -> str:
    """
    Generate HR table only for employees found in attendance data.
    attendance_data: List of flat dicts (already unwrapped from "json")
    """
    
    # ----------------------------
    # BUILD ATTENDANCE MAP (NORMALIZED)
    # ----------------------------
    attendance_map = {}

    for emp in attendance_data:
        emp_code = str(emp.get("empCode", "")).strip().upper()
        department = str(emp.get("department", "")).strip().upper()

        if not emp_code or not department:
            continue

        key = f"{emp_code}_{department}"
        attendance_map[key] = emp

    rows_html = ""

    # ----------------------------
    # BUILD ROWS (ONLY FOR MATCHED EMPLOYEES)
    # ----------------------------
    for sal in salaries:
        emp_code = str(sal.get("Emp ID", "")).strip().upper()
        department = str(sal.get("Department", "")).strip().upper()
        emp_name = sal.get("Name", "")
        
        try:
            total_salary = float(sal.get("Total Salary", 0))
        except (ValueError, TypeError):
            total_salary = 0

        key = f"{emp_code}_{department}"
        emp = attendance_map.get(key)

        # **CRITICAL: Skip if no attendance data**
        if not emp:
            continue

        # ----------------------------
        # USE ACTUAL ATTENDANCE VALUES
        # ----------------------------
        try:
            total_days = int(float(emp.get("totalWorkingDays", 0)))
            present_days = float(emp.get("presentDays", 0))
            absent_days = float(emp.get("absentDays", 0))
            holidays = int(float(emp.get("holidays", 0)))
        except (ValueError, TypeError):
            continue
            
        total_hours = str(emp.get("totalWorkingHours", "N/A"))

        # ----------------------------
        # CALCULATE SALARY
        # ----------------------------
        total_days_worked = present_days + holidays
        daily_salary = total_salary / total_days if total_days > 0 else 0
        salary_before_deduction = total_days_worked * daily_salary

        other_deduction = 1500 if total_salary == 21500 else 0

        net_salary = max(
            0,
            salary_before_deduction - PF_TAX - other_deduction
        )

        rows_html += f"""
        <tr>
          <td>{department}</td>
          <td>{emp_code}</td>
          <td>{emp_name}</td>
          <td>{total_days}</td>
          <td>{total_days_worked:.1f}</td>
          <td>{present_days:.1f}</td>
          <td>{absent_days:.1f}</td>
          <td>{holidays}</td>
          <td>{total_hours}</td>
          <td>₹{PF_TAX}</td>
          <td>₹{other_deduction}</td>
          <td>₹{total_salary:.2f}</td>
          <td>₹{net_salary:.2f}</td>
        </tr>
        """

    if not rows_html:
        rows_html = """
        <tr>
          <td colspan="13" style="text-align:center; color:red;">
            No matching employees found between attendance and salary data
          </td>
        </tr>
        """

    return f"""
    <table border="1" cellpadding="6" cellspacing="0">
      <tr>
        <th>Department</th>
        <th>Employee Code</th>
        <th>Employee Name</th>
        <th>Total Days in a Month</th>
        <th>Total Days Worked</th>
        <th>Present Days</th>
        <th>Absent Days</th>
        <th>Holidays</th>
        <th>Total Working Hours</th>
        <th>PF / TAX Deduction</th>
        <th>Other Deductions</th>
        <th>Total Salary</th>
        <th>Net Salary</th>
      </tr>
      {rows_html}
    </table>
    """