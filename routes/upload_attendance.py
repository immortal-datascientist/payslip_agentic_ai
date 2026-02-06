#-------------------------------
# Ajay claude code
#-------------------------------

# routes/upload_attendance.py

from fastapi import APIRouter, UploadFile, File
from fastapi.responses import HTMLResponse

from services.excel_reader import read_attendance_excel
from services.attendance_parser import prepare_attendance_file
from services.attendance_apply import apply_holidays_to_employees
from services.google_sheets import get_holidays, get_salary_details
from services.payroll_calculator import generate_payslips
from services.hr_table_generator import generate_hr_table
from services.pdf_generator import generate_payslip_with_preview
from services.email_service import send_payslips_batch

router = APIRouter()


@router.post("/upload-attendance", response_class=HTMLResponse)
async def upload_attendance(file: UploadFile = File(...)):
    # -------------------------------------------------
    # 1. READ EXCEL FILE
    # -------------------------------------------------
    file_bytes = await file.read()
    excel_rows = read_attendance_excel(file_bytes)

    # -------------------------------------------------
    # 2. PREPARE ATTENDANCE (n8n Prepare Attendance)
    # -------------------------------------------------
    prepared_items = prepare_attendance_file(excel_rows)

    # -------------------------------------------------
    # 3. APPLY HOLIDAYS (n8n Apply Holidays)
    # -------------------------------------------------
    holidays = get_holidays()
    attendance_with_holidays = apply_holidays_to_employees(
        prepared_items,
        holidays
    )

    # Unwrap the result after applying holidays
    attendance_data = [item["json"] for item in attendance_with_holidays]

    # -------------------------------------------------
    # 4. SALARY DETAILS (Google Sheets)
    # -------------------------------------------------
    salaries = get_salary_details()

    # -------------------------------------------------
    # 5. GENERATE PAYSLIPS WITH COMPLETE DATA
    # -------------------------------------------------
    payslips = generate_payslips(
        attendance_data,
        salaries
    )

    if not payslips:
        return """
        <html>
          <body>
            <h2>Error: No Payslips Generated</h2>
            <p>No matching employees found between attendance and salary data.</p>
          </body>
        </html>
        """

    # -------------------------------------------------
    # 6. GENERATE PDFs FOR ALL PAYSLIPS
    # -------------------------------------------------
    print("📄 Generating PDFs for all payslips...")
    payslips_with_pdfs = []
    first_payslip_preview = None
    
    for idx, payslip in enumerate(payslips):
        print(f"   Generating PDF {idx + 1}/{len(payslips)} for {payslip['empName']}...")
        
        # Generate PDF and HTML preview
        result = generate_payslip_with_preview(payslip)
        
        # Add PDF path to payslip data
        payslip['pdf_path'] = result['pdf_path']
        payslips_with_pdfs.append(payslip)
        
        # Store first payslip preview for response
        if idx == 0:
            first_payslip_preview = result['html_preview']
    
    print(f"✅ Generated {len(payslips_with_pdfs)} PDFs successfully")

    # -------------------------------------------------
    # 7. GENERATE HR TABLE
    # -------------------------------------------------
    hr_html = generate_hr_table(
        attendance_data,
        salaries
    )

    # -------------------------------------------------
    # 8. SEND EMAILS WITH PDF ATTACHMENTS
    # -------------------------------------------------
    print("📧 Sending payslips via email...")
    email_results = send_payslips_batch(payslips_with_pdfs)

    # -------------------------------------------------
    # 9. RESPONSE (Postman Output)
    # -------------------------------------------------
    
    # Email summary
    email_summary = f"""
    <div style="background-color: #e8f5e9; padding: 15px; margin: 20px 0; border-left: 4px solid #4caf50;">
        <h3>📧 Email Sending Summary</h3>
        <ul>
            <li><strong>✅ Successfully Sent:</strong> {email_results['sent']} emails</li>
            <li><strong>❌ Failed:</strong> {email_results['failed']} emails</li>
            <li><strong>⏭️ Skipped (No Email):</strong> {email_results['skipped']} employees</li>
            <li><strong>📊 Total Payslips Generated:</strong> {len(payslips_with_pdfs)}</li>
        </ul>
    </div>
    """
    
    # PDF generation summary
    pdf_summary = f"""
    <div style="background-color: #e3f2fd; padding: 15px; margin: 20px 0; border-left: 4px solid #2196f3;">
        <h3>📄 PDF Generation Summary</h3>
        <ul>
            <li><strong>Total PDFs Created:</strong> {len(payslips_with_pdfs)}</li>
            <li><strong>Output Directory:</strong> output_pdfs/</li>
        </ul>
        <p style="margin-top: 10px; font-size: 14px; color: #555;">
            <strong>Note:</strong> All PDFs have been generated using the React template design.
        </p>
    </div>
    """

    return f"""
    <html>
      <head>
        <style>
          body {{
            font-family: Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
          }}
          h2 {{
            color: #00a693;
            border-bottom: 2px solid #00a693;
            padding-bottom: 10px;
          }}
          .section {{
            background-color: white;
            padding: 20px;
            margin: 20px 0;
            border-radius: 5px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
          }}
        </style>
      </head>
      <body>
        <h1 style="color: #00a693; text-align: center;">🎉 Payroll Processing Complete</h1>
        
        {pdf_summary}
        
        {email_summary}
        
        <hr style="margin: 30px 0;"/>
        
        <div class="section">
          <h2>📄 Payslip Preview (First Employee - PDF Format)</h2>
          <p style="color: #666; font-size: 14px; margin-bottom: 15px;">
            This is how the payslip will appear in the PDF sent to employees.
          </p>
          {first_payslip_preview}
        </div>

        <hr style="margin: 30px 0;"/>

        <div class="section">
          <h2>👥 HR Salary Summary (All Employees)</h2>
          {hr_html}
        </div>
        
        <div style="text-align: center; margin-top: 30px; padding: 20px; background-color: #f0f0f0; border-radius: 5px;">
          <p style="color: #666; font-size: 14px;">
            ✅ All payslips have been generated as PDFs and sent via email.<br>
            Check the <strong>output_pdfs/</strong> folder for generated files.
          </p>
        </div>
      </body>
    </html>
    """


















