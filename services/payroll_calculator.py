#------------------------------------
# Ajay claude code
#------------------------------------



# services/payroll_calculator.py

from typing import List, Dict
from datetime import datetime

# ================================
# CONSTANTS
# ================================
PF_TAX = 2000
PROFESSIONAL_TAX = 200
COMPANY_LOGO = "/static/company_logo.png"


# ================================
# SALARY BREAKDOWN CALCULATOR
# ================================
def calculate_salary_components(total_salary: float) -> Dict:
    """
    Break down total salary into components (Basic, HRA, etc.)
    Adjust these percentages based on your company policy
    """
    basic_salary = total_salary * 0.40      # 40% of total
    hra = total_salary * 0.30               # 30% of total
    conveyance = total_salary * 0.10        # 10% of total
    medical_allowance = total_salary * 0.10  # 10% of total
    special_allowance = total_salary * 0.10  # 10% of total
    
    return {
        'basicSalary': round(basic_salary, 2),
        'hra': round(hra, 2),
        'conveyance': round(conveyance, 2),
        'medicalAllowance': round(medical_allowance, 2),
        'specialAllowance': round(special_allowance, 2),
    }


# ================================
# BUILD ATTENDANCE MAP
# ================================
def build_attendance_map(attendance_employees: List[Dict]) -> Dict:
    """
    Build a map keyed by empCode_department (both normalized to uppercase)
    """
    attendance_map = {}
    
    for emp in attendance_employees:
        emp_code = str(emp.get('empCode', '')).strip().upper()
        department = str(emp.get('department', '')).strip().upper()
        
        if not emp_code or not department:
            continue
            
        key = f"{emp_code}_{department}"
        attendance_map[key] = emp
    
    return attendance_map


# ================================
# GENERATE INDIVIDUAL PAYSLIPS
# ================================
def generate_payslips(
    attendance_employees: List[Dict],
    salaries: List[Dict],
) -> List[Dict]:
    """
    Generate payslips with COMPLETE data structure for React template.
    Returns both legacy 'html' field and new detailed fields for PDF generation.
    """
    
    attendance_map = build_attendance_map(attendance_employees)
    output = []

    for sal in salaries:
        emp_code = str(sal.get("Emp ID", "")).strip().upper()
        department = str(sal.get("Department", "")).strip().upper()
        emp_name = sal.get("Name", "")
        
        try:
            total_salary = float(sal.get("Total Salary", 0))
        except (ValueError, TypeError):
            total_salary = 0
            
        mail_id = str(sal.get("Mail ID", "")).strip()

        key = f"{emp_code}_{department}"
        emp = attendance_map.get(key)

        # **CRITICAL: Only generate payslip if attendance exists**
        if not emp:
            continue

        # ----------------------------
        # EXTRACT ATTENDANCE VALUES
        # ----------------------------
        try:
            total_days = int(float(emp.get("totalWorkingDays", 0)))
            present_days = float(emp.get("presentDays", 0))
            absent_days = float(emp.get("absentDays", 0))
            holidays = int(float(emp.get("holidays", 0)))
        except (ValueError, TypeError):
            continue
            
        total_hours = str(emp.get("totalWorkingHours", "N/A"))
        month = str(emp.get("month", "N/A"))
        year = str(emp.get("year", "N/A"))

        # ----------------------------
        # CALCULATE SALARY COMPONENTS
        # ----------------------------
        salary_components = calculate_salary_components(total_salary)
        
        total_days_worked = present_days + holidays
        daily_salary = total_salary / total_days if total_days > 0 else 0
        
        # Calculate gross earnings (pro-rated for days worked)
        gross_earnings = total_days_worked * daily_salary
        
        # Calculate LOP (Loss of Pay) deduction
        lop_days = absent_days
        lop_deduction = lop_days * daily_salary
        
        # Calculate deductions
        pf_deduction = PF_TAX
        professional_tax = PROFESSIONAL_TAX if total_salary > 21000 else 0
        other_deduction = 1500 if total_salary == 21500 else 0
        
        total_deductions = pf_deduction + professional_tax + lop_deduction + other_deduction
        
        # Calculate net salary
        net_salary = max(0, gross_earnings - total_deductions)
        
        # ----------------------------
        # ADDITIONAL FIELDS FROM SALARY SHEET
        # ----------------------------
        designation = str(sal.get("Designation", "N/A"))
        join_date = str(sal.get("Date of Joining", "N/A"))
        date_of_birth = str(sal.get("Date of Birth", "N/A"))
        pan_number = str(sal.get("PAN Number", "N/A"))
        bank_name = str(sal.get("Bank Name", "N/A"))
        bank_branch = str(sal.get("Bank Branch", "N/A"))
        bank_account = str(sal.get("Bank Account Number", "N/A"))
        pf_account = str(sal.get("PF Account Number", "N/A"))
        
        # Leave balance (can be fetched from another sheet or defaulted)
        opening_balance = int(sal.get("Opening Leave Balance", 12))  # Default 12 days
        leaves_taken = int(lop_days)  # Simplified: LOP = leaves taken
        closing_balance = opening_balance - leaves_taken
        
        # ----------------------------
        # LEGACY HTML (for backward compatibility)
        # ----------------------------
        html = f"""
<!DOCTYPE html>
<html>
<head>
  <style>
    body {{ font-family: "Times New Roman"; background:#f4f6f8; }}
    .box {{ max-width:800px; margin:auto; background:#fff; padding:20px; border:2px solid #00a693; }}
    table {{ width:100%; border-collapse:collapse; margin-top:10px; }}
    td, th {{ border:1px solid #00a693; padding:6px; font-size:14px; }}
    .header {{ text-align:center; border-bottom:3px solid #00a693; }}
    .net {{ text-align:center; font-size:22px; font-weight:bold; margin-top:15px; }}
  </style>
</head>

<body>
<div class="box">
  <div class="header">
    <img src="{COMPANY_LOGO}" height="70"/><br/>
    <h2>Salary Slip - {month} {year}</h2>
  </div>

  <table>
    <tr><td><b>Name</b></td><td>{emp_name}</td><td><b>Emp Code</b></td><td>{emp_code}</td></tr>
    <tr><td><b>Department</b></td><td>{department}</td><td><b>Total Days</b></td><td>{total_days}</td></tr>
    <tr><td><b>Days Worked</b></td><td>{total_days_worked:.1f}</td><td><b>Absent</b></td><td>{absent_days:.1f}</td></tr>
    <tr><td><b>Holidays</b></td><td>{holidays}</td><td><b>Total Hours</b></td><td>{total_hours}</td></tr>
  </table>

  <table>
    <tr><th>Earnings</th><th>Amount</th><th>Deductions</th><th>Amount</th></tr>
    <tr><td>Total Salary</td><td>₹{total_salary:.2f}</td><td>PF / TAX</td><td>₹{PF_TAX}</td></tr>
    <tr><td></td><td></td><td>Other</td><td>₹{other_deduction}</td></tr>
  </table>

  <div class="net">NET SALARY : ₹{net_salary:.2f}</div>
</div>
</body>
</html>
"""

        # ----------------------------
        # COMPLETE PAYSLIP DATA STRUCTURE
        # ----------------------------
        payslip_dict = {
            # Basic Info
            "empCode": emp_code,
            "empName": emp_name,
            "department": department,
            "designation": designation,
            "mailId": mail_id,
            "month": month,
            "year": year,
            
            # Employee Details
            "joinDate": join_date,
            "dateOfBirth": date_of_birth,
            "panNumber": pan_number,
            
            # Bank Details
            "bankName": bank_name,
            "bankBranch": bank_branch,
            "bankAccount": bank_account,
            "pfAccount": pf_account,
            
            # Attendance
            "workingDays": total_days,
            "presentDays": present_days,
            "absentDays": absent_days,
            "holidays": holidays,
            "totalWorkingHours": total_hours,
            
            # Salary Components (Earnings)
            "basicSalary": salary_components['basicSalary'],
            "hra": salary_components['hra'],
            "conveyance": salary_components['conveyance'],
            "medicalAllowance": salary_components['medicalAllowance'],
            "specialAllowance": salary_components['specialAllowance'],
            "overtimePay": 0,  # Can be calculated based on overtime hours
            "grossEarnings": round(gross_earnings, 2),
            
            # Deductions
            "pfDeduction": pf_deduction,
            "professionalTax": professional_tax,
            "lopDeduction": round(lop_deduction, 2),
            "otherDeduction": other_deduction,
            "totalDeductions": round(total_deductions, 2),
            
            # Net Salary
            "netSalary": round(net_salary, 2),
            
            # Leave Information
            "openingBalance": opening_balance,
            "leavesTaken": leaves_taken,
            "closingBalance": closing_balance,
            "lopDays": int(lop_days),
            "paidDays": int(total_days_worked),
            "monthDays": total_days,
            "lopReason": f"Absent for {int(lop_days)} days" if lop_days > 0 else "No LOP deductions for this period",
            
            # Generation Info
            "generationDate": datetime.now().strftime("%d %B %Y"),
            
            # Legacy HTML (for backward compatibility)
            "html": html,
        }
        
        output.append(payslip_dict)

    return output












