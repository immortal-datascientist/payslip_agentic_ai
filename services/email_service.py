#---------------------------------
# Ajay claude code
#---------------------------------

# services/email_service.py

from dotenv import load_dotenv
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from typing import List, Dict
import ssl
from pathlib import Path

# Load environment variables from .env file
load_dotenv()

# ================================
# EMAIL CONFIGURATION (cPanel)
# ================================
MAIL_HOST = os.getenv("MAIL_HOST", "mail.ifit.co.in")
MAIL_PORT = int(os.getenv("MAIL_PORT", "465"))
MAIL_USER = os.getenv("MAIL_USER")
MAIL_PASS = os.getenv("MAIL_PASS")
SENDER_NAME = os.getenv("SENDER_NAME", "HR Department")


# ================================
# SEND SINGLE EMAIL WITH PDF ATTACHMENT
# ================================
def send_payslip_email(
    recipient_email: str,
    employee_name: str,
    employee_code: str,
    month: str,
    year: str,
    pdf_path: str
) -> bool:
    """
    Send a payslip email with PDF attachment.
    
    Args:
        recipient_email: Employee email address
        employee_name: Employee name
        employee_code: Employee ID
        month: Payslip month
        year: Payslip year
        pdf_path: Path to the PDF file to attach
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    
    if not recipient_email or not recipient_email.strip():
        return False
    
    # Check if PDF file exists
    if not Path(pdf_path).exists():
        print(f"PDF file not found: {pdf_path}")
        return False
    
    try:
        # Create message
        msg = MIMEMultipart('mixed')
        msg['Subject'] = f'Payslip for {month} {year} - {employee_name}'
        msg['From'] = f'{SENDER_NAME} <{MAIL_USER}>'
        msg['To'] = recipient_email
        
        # Email body (HTML)
        html_body = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
        }}
        .email-header {{
            background-color: #00a693;
            color: white;
            padding: 20px;
            text-align: center;
            border-radius: 5px 5px 0 0;
        }}
        .email-body {{
            padding: 30px;
            background-color: #f9f9f9;
        }}
        .email-body p {{
            margin: 15px 0;
        }}
        .highlight {{
            background-color: #fff;
            padding: 15px;
            border-left: 4px solid #00a693;
            margin: 20px 0;
        }}
        .footer {{
            margin-top: 30px;
            padding: 20px;
            background-color: #f4f6f8;
            text-align: center;
            font-size: 12px;
            color: #666;
            border-radius: 0 0 5px 5px;
        }}
        .button {{
            display: inline-block;
            padding: 10px 20px;
            background-color: #00a693;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            margin: 10px 0;
        }}
    </style>
</head>
<body>
    <div class="email-header">
        <h2>📄 Payslip for {month} {year}</h2>
    </div>
    
    <div class="email-body">
        <p>Dear <strong>{employee_name}</strong> (Employee ID: {employee_code}),</p>
        
        <p>Greetings from the HR Department!</p>
        
        <div class="highlight">
            <p><strong>Your salary slip for {month} {year} is now available.</strong></p>
            <p>Please find your detailed payslip attached as a PDF document to this email.</p>
        </div>
        
        <p>Key points to remember:</p>
        <ul>
            <li>Please review your payslip carefully</li>
            <li>Keep this document for your records</li>
            <li>Contact HR if you have any questions or discrepancies</li>
        </ul>
        
        <p>If you have any queries regarding your salary or deductions, please feel free to reach out to the HR Department.</p>
        
        <p>Best regards,<br>
        <strong>HR Department</strong></p>
    </div>
    
    <div class="footer">
        <p>This is an automated email. Please do not reply to this email.</p>
        <p>For queries, please contact: hr@yourcompany.com</p>
        <p style="margin-top: 15px; font-style: italic;">
            "Your payslip is confidential. Please keep it secure."
        </p>
    </div>
</body>
</html>
"""
        
        # Attach HTML body
        html_part = MIMEText(html_body, 'html')
        msg.attach(html_part)
        
        # Attach PDF
        with open(pdf_path, 'rb') as pdf_file:
            pdf_attachment = MIMEApplication(pdf_file.read(), _subtype='pdf')
            pdf_filename = f"Payslip_{employee_code}_{month}_{year}.pdf"
            pdf_attachment.add_header('Content-Disposition', 'attachment', filename=pdf_filename)
            msg.attach(pdf_attachment)
        
        # ================================
        # PORT 465 = SSL (not TLS!)
        # ================================
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        
        # Use SMTP_SSL for port 465
        with smtplib.SMTP_SSL(MAIL_HOST, MAIL_PORT, timeout=15, context=context) as server:
            server.login(MAIL_USER, MAIL_PASS)
            server.send_message(msg)
        
        return True
        
    except Exception as e:
        print(f"Failed to send email to {recipient_email}: {str(e)}")
        return False


# ================================
# SEND BATCH EMAILS WITH PDFs
# ================================
def send_payslips_batch(payslips_with_pdfs: List[Dict]) -> Dict[str, int]:
    """
    Send payslips with PDF attachments to all employees who have email addresses.
    
    Args:
        payslips_with_pdfs: List of dicts with keys: empCode, empName, mailId, month, year, pdf_path
    
    Returns:
        Dict with counts: {"sent": int, "failed": int, "skipped": int}
    """
    
    results = {
        "sent": 0,
        "failed": 0,
        "skipped": 0
    }
    
    for payslip in payslips_with_pdfs:
        email = str(payslip.get("mailId", "")).strip()
        
        # Skip if no email
        if not email or email.lower() in ["", "n/a", "na", "none"]:
            results["skipped"] += 1
            continue
        
        # Extract details
        emp_name = payslip.get("empName", "Employee")
        emp_code = payslip.get("empCode", "N/A")
        month = payslip.get("month", "N/A")
        year = payslip.get("year", "N/A")
        pdf_path = payslip.get("pdf_path", "")
        
        # Validate PDF path
        if not pdf_path or not Path(pdf_path).exists():
            print(f"⚠️  PDF not found for {emp_name}, skipping email...")
            results["failed"] += 1
            continue
        
        # Send email
        print(f"📤 Sending payslip to {emp_name} ({email})...")
        success = send_payslip_email(
            recipient_email=email,
            employee_name=emp_name,
            employee_code=emp_code,
            month=month,
            year=year,
            pdf_path=pdf_path
        )
        
        if success:
            results["sent"] += 1
            print(f"   ✅ Sent successfully")
        else:
            results["failed"] += 1
            print(f"   ❌ Failed to send")
    
    return results










