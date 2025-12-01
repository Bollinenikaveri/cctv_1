"""Professional enterprise-grade email utility functions for CCTV/DVR security alerts with attractive CSS."""

from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from pydantic import EmailStr
from datetime import datetime
from core.config import get_settings

settings = get_settings()


def get_mail_config() -> ConnectionConfig:
    """Get email configuration from settings."""
    return ConnectionConfig(
        MAIL_USERNAME=settings.mail_username,
        MAIL_PASSWORD=settings.mail_password,
        MAIL_FROM=settings.mail_from,
        MAIL_PORT=settings.mail_port,
        MAIL_SERVER=settings.mail_server,
        MAIL_STARTTLS=settings.mail_starttls,
        MAIL_SSL_TLS=settings.mail_ssl_tls,
        USE_CREDENTIALS=True,
        VALIDATE_CERTS=True,
    )


async def send_google_signin_alert(email: EmailStr, name: str):
    """Send professional Google Sign-In alert (keeping original as requested)."""
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head><style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #1f2937; background-color: #f3f4f6; margin: 0; padding: 0; }}
    .container {{ max-width: 600px; margin: 20px auto; background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
    .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 35px; text-align: center; }}
    .header h1 {{ margin: 0; font-size: 26px; font-weight: 600; }}
    .content {{ padding: 30px; }}
    .box {{ padding: 20px; margin: 20px 0; border-radius: 8px; border-left: 4px solid; }}
    .details-box {{ background: #f0f4ff; border-color: #667eea; }}
    .warning-box {{ background: #fff3cd; border-color: #ffc107; }}
    .footer {{ background: #f9fafb; padding: 20px; text-align: center; color: #6b7280; font-size: 13px; border-top: 1px solid #e5e7eb; }}
</style></head>
<body>
<div class="container">
    <div class="header">
        <h1>🔐 New Google Sign-In Detected</h1>
        <p style="margin: 8px 0 0 0; opacity: 0.95; font-size: 14px;">Cyber Sankalp — Automated CCTV VAPT</p>
    </div>
    <div class="content">
        <p style="font-size: 16px;">Hello <strong style="color: #667eea;">{name}</strong>,</p>
        <p>A new <strong>Google Sign-In</strong> was detected on your Cyber Sankalp account.</p>
        
        <div class="box details-box">
            <h3 style="color: #667eea; margin-top: 0;">🔎 Login Details</h3>
            <p><strong>User:</strong> {name}</p>
            <p><strong>Email:</strong> {email}</p>
            <p><strong>Method:</strong> Google Sign-In</p>
            <p><strong>Time:</strong> {timestamp}</p>
        </div>
        
        <div class="box warning-box">
            <p style="margin: 0; font-weight: 600; color: #856404;">⚠️ If this was NOT you, please secure your account immediately and contact support.</p>
        </div>
        
        <p style="margin-top: 30px; color: #6b7280;">Thank you,<br><strong style="color: #1f2937;">Cyber Sankalp — CCTV VAPT Security Team</strong></p>
    </div>
    <div class="footer">
        <p>Emails sent from <strong>cctvvapt@gmail.com</strong></p>
        <p style="margin: 5px 0 0 0;">This is an automated security alert from CCTV VAPT Platform</p>
    </div>
</div>
</body>
</html>"""
        
        message = MessageSchema(
            subject="🔐 New Google Sign-In on Your CCTV VAPT Account",
            recipients=[email],
            body=html_content,
            subtype="html"
        )
        fm = FastMail(get_mail_config())
        await fm.send_message(message)
        print(f"✅ Google Sign-In alert sent to {email}")
    except Exception as e:
        print(f"⚠️ Failed to send alert: {str(e)}")


async def send_test_email(email: EmailStr, name: str = "User"):
    """Send test email with colorful styling."""
    try:
        html_content = f"""
<!DOCTYPE html>
<html>
<head><style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.7; color: #1f2937; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); margin: 0; padding: 20px; }}
    .container {{ max-width: 600px; margin: 0 auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,0.3); }}
    .header {{ background: linear-gradient(135deg, #10b981 0%, #059669 100%); color: white; padding: 40px; text-align: center; }}
    .header h1 {{ margin: 0; font-size: 32px; font-weight: 700; text-shadow: 0 2px 4px rgba(0,0,0,0.2); }}
    .content {{ padding: 40px; }}
    .success-badge {{ background: linear-gradient(135deg, #10b981, #059669); color: white; padding: 15px 25px; border-radius: 50px; display: inline-block; font-weight: 600; margin: 20px 0; box-shadow: 0 4px 15px rgba(16,185,129,0.4); }}
    .footer {{ background: linear-gradient(to right, #f9fafb, #f3f4f6); padding: 25px; text-align: center; color: #6b7280; font-size: 13px; }}
</style></head>
<body>
<div class="container">
    <div class="header">
        <h1>🧪 Test Email Successful!</h1>
        <p style="margin: 10px 0 0 0; opacity: 0.95; font-size: 16px;">CCTV VAPT Notification System</p>
    </div>
    <div class="content">
        <p style="font-size: 18px; text-align: center;">Hello <strong style="color: #10b981; font-size: 20px;">{name}</strong>,</p>
        <div style="text-align: center;">
            <span class="success-badge">✅ Your Email System is Working Perfectly!</span>
        </div>
        <p style="font-size: 16px; color: #4b5563; text-align: center; margin-top: 25px;">This is a test email to confirm that your notification settings are configured correctly.</p>
        <p style="color: #6b7280; font-size: 14px; text-align: center; margin-top: 30px;">If you did not request this, please ignore the message.</p>
        <p style="margin-top: 40px; text-align: center; color: #6b7280;">Regards,<br><strong style="color: #1f2937; font-size: 16px;">Cyber Sankalp — CCTV VAPT Platform</strong></p>
    </div>
    <div class="footer">
        <p><strong>cctvvapt@gmail.com</strong></p>
        <p style="margin: 5px 0 0 0;">Powered by Cyber Sankalp Security</p>
    </div>
</div>
</body>
</html>"""
        
        message = MessageSchema(
            subject="🧪 Test Email — CCTV VAPT Notification System Working",
            recipients=[email],
            body=html_content,
            subtype="html"
        )
        fm = FastMail(get_mail_config())
        await fm.send_message(message)
        print(f"✅ Test email sent to {email}")
    except Exception as e:
        print(f"⚠️ Failed: {str(e)}")
        raise


async def send_critical_device_compromise_alert(
    email: EmailStr, 
    name: str,
    device_name: str,
    device_ip: str,
    incident_type: str,
    failed_attempts: int = 0,
    attacker_ip: str = "Unknown",
    firmware_details: str = "N/A"
):
    """Send critical alert with dramatic red styling."""
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head><style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.7; color: #1f2937; background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%); margin: 0; padding: 20px; }}
    .container {{ max-width: 650px; margin: 0 auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,0.4); border: 3px solid #dc2626; }}
    .header {{ background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%); color: white; padding: 40px; text-align: center; position: relative; }}
    .header::before {{ content: ''; position: absolute; top: 0; left: 0; right: 0; height: 5px; background: linear-gradient(90deg, #ff0000, #ff6b6b, #ff0000); }}
    .header h1 {{ margin: 0; font-size: 34px; font-weight: 800; text-shadow: 0 3px 6px rgba(0,0,0,0.3); animation: pulse 2s infinite; }}
    @keyframes pulse {{ 0%, 100% {{ transform: scale(1); }} 50% {{ transform: scale(1.05); }} }}
    .content {{ padding: 40px; }}
    .critical-badge {{ background: #dc2626; color: white; padding: 8px 20px; border-radius: 25px; font-weight: 700; font-size: 14px; display: inline-block; box-shadow: 0 4px 15px rgba(220,38,38,0.5); }}
    .section {{ background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%); padding: 25px; margin: 20px 0; border-radius: 12px; border-left: 5px solid #dc2626; box-shadow: 0 4px 10px rgba(220,38,38,0.1); }}
    .section h3 {{ color: #dc2626; margin-top: 0; font-size: 20px; font-weight: 700; }}
    .evidence {{ background: linear-gradient(135deg, #fff7ed 0%, #ffedd5 100%); padding: 25px; margin: 20px 0; border-radius: 12px; border-left: 5px solid #ea580c; }}
    .evidence h3 {{ color: #ea580c; margin-top: 0; font-size: 20px; }}
    .action {{ background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%); padding: 25px; margin: 20px 0; border-radius: 12px; border-left: 5px solid #f59e0b; }}
    .action h3 {{ color: #f59e0b; margin-top: 0; font-size: 20px; }}
    .urgent {{ background: #dc2626; color: white; padding: 20px; border-radius: 10px; text-align: center; font-weight: 700; font-size: 16px; margin: 25px 0; box-shadow: 0 6px 20px rgba(220,38,38,0.4); }}
    .footer {{ background: linear-gradient(to right, #f9fafb, #f3f4f6); padding: 25px; text-align: center; color: #6b7280; font-size: 13px; }}
</style></head>
<body>
<div class="container">
    <div class="header">
        <h1>🚨 CRITICAL ALERT</h1>
        <p style="margin: 10px 0 0 0; opacity: 0.95; font-size: 17px; font-weight: 600;">CCTV/DVR Device Possibly Compromised</p>
    </div>
    <div class="content">
        <p style="font-size: 18px;">Hello <strong style="color: #dc2626; font-size: 20px;">{name}</strong>,</p>
        <p style="font-size: 16px; font-weight: 600; color: #dc2626;">A <strong>critical security event</strong> was detected on one of your CCTV/DVR devices.</p>
        
        <div class="section">
            <h3>🔴 Incident Summary</h3>
            <p><strong>Device Name:</strong> {device_name}</p>
            <p><strong>IP Address:</strong> {device_ip}</p>
            <p><strong>Detected At:</strong> {timestamp}</p>
            <p><span class="critical-badge">CRITICAL</span></p>
            <p><strong>Type:</strong> {incident_type}</p>
        </div>
        
        <div class="evidence">
            <h3>🔍 Evidence Collected</h3>
            <p>• Failed login attempts: <strong>{failed_attempts}</strong></p>
            <p>• Access from suspicious IP: <strong>{attacker_ip}</strong></p>
            <p>• Firmware exploit: <strong>{firmware_details}</strong></p>
            <p>• Unauthorized configuration changes detected</p>
            <p>• RTSP stream exposure risk</p>
        </div>
        
        <div class="action">
            <h3>⚠ Recommended Immediate Action</h3>
            <p>• Disconnect device from the network</p>
            <p>• Change device and DVR passwords</p>
            <p>• Update firmware immediately</p>
            <p>• Review logs on the Cyber Sankalp dashboard</p>
            <p>• Enable emergency lockdown if necessary</p>
        </div>
        
        <div class="urgent">
            This is a high-severity threat. Please address immediately.
        </div>
        
        <p style="margin-top: 35px; text-align: center; color: #6b7280;">Regards,<br><strong style="color: #1f2937; font-size: 17px;">Cyber Sankalp Monitoring Team</strong><br><em style="color: #10b981; font-size: 15px;">"Securing India's Surveillance Infrastructure"</em></p>
    </div>
    <div class="footer">
        <p><strong>cctvvapt@gmail.com</strong></p>
    </div>
</div>
</body>
</html>"""
        
        message = MessageSchema(
            subject="🚨 CRITICAL ALERT — CCTV/DVR Device Possibly Compromised",
            recipients=[email],
            body=html_content,
            subtype="html"
        )
        fm = FastMail(get_mail_config())
        await fm.send_message(message)
        print(f"✅ Critical alert sent to {email}")
    except Exception as e:
        print(f"⚠️ Failed: {str(e)}")


async def send_high_severity_vulnerability_alert(
    email: EmailStr,
    name: str,
    device_name: str,
    model: str,
    firmware: str,
    cve_id: str,
    cve_summary: str,
    recommended_firmware: str = "Latest version"
):
    """Send high-severity vulnerability alert with vibrant orange styling."""
    try:
        html_content = f"""
<!DOCTYPE html>
<html>
<head><style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.7; color: #1f2937; background: linear-gradient(135deg, #f97316 0%, #ea580c 100%); margin: 0; padding: 20px; }}
    .container {{ max-width: 650px; margin: 0 auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,0.3); }}
    .header {{ background: linear-gradient(135deg, #f97316 0%, #ea580c 100%); color: white; padding: 40px; text-align: center; }}
    .header h1 {{ margin: 0; font-size: 32px; font-weight: 700; text-shadow: 0 3px 6px rgba(0,0,0,0.2); }}
    .content {{ padding: 40px; }}
    .high-badge {{ background: linear-gradient(135deg, #f97316, #ea580c); color: white; padding: 8px 20px; border-radius: 25px; font-weight: 700; font-size: 13px; display: inline-block; box-shadow: 0 4px 15px rgba(249,115,22,0.5); }}
    .vuln-section {{ background: linear-gradient(135deg, #fff7ed 0%, #ffedd5 100%); padding: 25px; margin: 20px 0; border-radius: 12px; border-left: 5px solid #f97316; box-shadow: 0 4px 10px rgba(249,115,22,0.1); }}
    .vuln-section h3 {{ color: #f97316; margin-top: 0; font-size: 20px; font-weight: 700; }}
    .fix-section {{ background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%); padding: 25px; margin: 20px 0; border-radius: 12px; border-left: 5px solid #10b981; }}
    .fix-section h3 {{ color: #10b981; margin-top: 0; font-size: 20px; }}
    .footer {{ background: linear-gradient(to right, #f9fafb, #f3f4f6); padding: 25px; text-align: center; color: #6b7280; font-size: 13px; }}
</style></head>
<body>
<div class="container">
    <div class="header">
        <h1>⚠️ HIGH SEVERITY Vulnerability</h1>
        <p style="margin: 10px 0 0 0; opacity: 0.95; font-size: 16px;">Found in Your CCTV/DVR Device</p>
    </div>
    <div class="content">
        <p style="font-size: 18px;">Hello <strong style="color: #f97316; font-size: 20px;">{name}</strong>,</p>
        <p style="font-size: 16px;">A <strong>new high-severity vulnerability</strong> has been identified in one of your CCTV or DVR devices.</p>
        
        <div class="vuln-section">
            <h3>🟠 Vulnerability Details</h3>
            <p><strong>Device:</strong> {device_name}</p>
            <p><strong>Vendor/Model:</strong> {model}</p>
            <p><strong>Firmware Version:</strong> {firmware}</p>
            <p><span class="high-badge">HIGH SEVERITY</span></p>
            <p><strong>CVE ID:</strong> {cve_id}</p>
            <p><strong>CVE Summary:</strong> {cve_summary}</p>
        </div>
        
        <div class="fix-section">
            <h3>🛠 Recommended Fix</h3>
            <p>• Update firmware to: <strong>{recommended_firmware}</strong></p>
            <p>• Disable exposed RTSP/ONVIF services</p>
            <p>• Block public access immediately</p>
            <p>• Apply hardening checklist from the dashboard</p>
        </div>
        
        <p style="margin-top: 35px; text-align: center; color: #6b7280;">Thank you,<br><strong style="color: #1f2937; font-size: 17px;">Cyber Sankalp — CCTV VAPT Team</strong></p>
    </div>
    <div class="footer">
        <p><strong>cctvvapt@gmail.com</strong></p>
    </div>
</div>
</body>
</html>"""
        
        message = MessageSchema(
            subject="⚠️ HIGH SEVERITY Vulnerability Found in Your CCTV/DVR Device",
            recipients=[email],
            body=html_content,
            subtype="html"
        )
        fm = FastMail(get_mail_config())
        await fm.send_message(message)
        print(f"✅ Vulnerability alert sent to {email}")
    except Exception as e:
        print(f"⚠️ Failed: {str(e)}")


async def send_ml_risk_prediction_alert(
    email: EmailStr,
    name: str,
    device_name: str,
    ip: str,
    risk_score: float,
    predicted_percentage: int,
    ml_reason: str
):
    """Send ML risk prediction with vibrant yellow/blue styling."""
    try:
        html_content = f"""
<!DOCTYPE html>
<html>
<head><style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.7; color: #1f2937; background: linear-gradient(135deg, #eab308 0%, #ca8a04 100%); margin: 0; padding: 20px; }}
    .container {{ max-width: 650px; margin: 0 auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,0.3); }}
    .header {{ background: linear-gradient(135deg, #eab308 0%, #ca8a04 100%); color: white; padding: 40px; text-align: center; }}
    .header h1 {{ margin: 0; font-size: 32px; font-weight: 700; text-shadow: 0 3px 6px rgba(0,0,0,0.2); }}
    .content {{ padding: 40px; }}
    .risk-section {{ background: linear-gradient(135deg, #fef9c3 0%, #fef08a 100%); padding: 25px; margin: 20px 0; border-radius: 12px; border-left: 5px solid #eab308; box-shadow: 0 4px 10px rgba(234,179,8,0.2); }}
    .risk-section h3 {{ color: #eab308; margin-top: 0; font-size: 20px; font-weight: 700; }}
    .ml-section {{ background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%); padding: 25px; margin: 20px 0; border-radius: 12px; border-left: 5px solid #3b82f6; }}
    .ml-section h3 {{ color: #3b82f6; margin-top: 0; font-size: 20px; }}
    .footer {{ background: linear-gradient(to right, #f9fafb, #f3f4f6); padding: 25px; text-align: center; color: #6b7280; font-size: 13px; }}
</style></head>
<body>
<div class="container">
    <div class="header">
        <h1>🟡 Security Notice</h1>
        <p style="margin: 10px 0 0 0; opacity: 0.95; font-size: 16px;">Increasing Risk Detected by Cyber Sankalp AI</p>
    </div>
    <div class="content">
        <p style="font-size: 18px;">Hello <strong style="color: #eab308; font-size: 20px;">{name}</strong>,</p>
        <p style="font-size: 16px;">Our <strong>machine learning system</strong> has detected an <strong>increasing risk pattern</strong> for the following device:</p>
        
        <div class="risk-section">
            <h3>🟡 Device Risk Summary</h3>
            <p><strong>Device:</strong> {device_name}</p>
            <p><strong>IP:</strong> {ip}</p>
            <p><strong>Current Risk Score:</strong> {risk_score}</p>
            <p><strong>Predicted Spike:</strong> {predicted_percentage}%</p>
            <p><strong>ML Reasoning:</strong> {ml_reason}</p>
        </div>
        
        <div class="ml-section">
            <h3>🧠 ML Flags Raised</h3>
            <p>• Anomalous traffic spikes</p>
            <p>• Possible brute-force attempts</p>
            <p>• Configuration drift</p>
            <p>• Outdated firmware</p>
            <p>• Known vulnerable service signatures</p>
        </div>
        
        <p style="font-size: 15px; color: #6b7280;">Please monitor this device closely.</p>
        
        <p style="margin-top: 35px; text-align: center; color: #6b7280;">Regards,<br><strong style="color: #1f2937; font-size: 17px;">Cyber Sankalp AI Security Engine</strong></p>
    </div>
    <div class="footer">
        <p><strong>cctvvapt@gmail.com</strong></p>
    </div>
</div>
</body>
</html>"""
        
        message = MessageSchema(
            subject="🟡 Security Notice — Increasing Risk Detected by Cyber Sankalp AI",
            recipients=[email],
            body=html_content,
            subtype="html"
        )
        fm = FastMail(get_mail_config())
        await fm.send_message(message)
        print(f"✅ ML risk alert sent to {email}")
    except Exception as e:
        print(f"⚠️ Failed: {str(e)}")


async def send_device_offline_alert(
    email: EmailStr,
    name: str,
    device_name: str,
    last_seen: str,
    ip: str,
    duration: str
):
    """Send device offline alert with cool blue styling."""
    try:
        html_content = f"""
<!DOCTYPE html>
<html>
<head><style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.7; color: #1f2937; background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%); margin: 0; padding: 20px; }}
    .container {{ max-width: 650px; margin: 0 auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,0.3); }}
    .header {{ background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%); color: white; padding: 40px; text-align: center; }}
    .header h1 {{ margin: 0; font-size: 32px; font-weight: 700; text-shadow: 0 3px 6px rgba(0,0,0,0.2); }}
    .content {{ padding: 40px; }}
    .status-section {{ background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%); padding: 25px; margin: 20px 0; border-radius: 12px; border-left: 5px solid #3b82f6; box-shadow: 0 4px 10px rgba(59,130,246,0.2); }}
    .status-section h3 {{ color: #3b82f6; margin-top: 0; font-size: 20px; font-weight: 700; }}
    .causes-section {{ background: linear-gradient(135deg, #f9fafb 0%, #f3f4f6 100%); padding: 25px; margin: 20px 0; border-radius: 12px; border-left: 5px solid #9ca3af; }}
    .causes-section h3 {{ color: #6b7280; margin-top: 0; font-size: 20px; }}
    .footer {{ background: linear-gradient(to right, #f9fafb, #f3f4f6); padding: 25px; text-align: center; color: #6b7280; font-size: 13px; }}
</style></head>
<body>
<div class="container">
    <div class="header">
        <h1>🔵 Notice</h1>
        <p style="margin: 10px 0 0 0; opacity: 0.95; font-size: 16px;">CCTV Camera or DVR Offline</p>
    </div>
    <div class="content">
        <p style="font-size: 18px;">Hello <strong style="color: #3b82f6; font-size: 20px;">{name}</strong>,</p>
        <p style="font-size: 16px;">We detected that one of your CCTV devices is <strong>offline or unreachable</strong>.</p>
        
        <div class="status-section">
            <h3>📌 Device Status</h3>
            <p><strong>Device:</strong> {device_name}</p>
            <p><strong>Last Seen:</strong> {last_seen}</p>
            <p><strong>IP Address:</strong> {ip}</p>
            <p><strong>Offline Duration:</strong> {duration}</p>
        </div>
        
        <div class="causes-section">
            <h3>Possible Causes</h3>
            <p>• Power outage</p>
            <p>• Internet disconnect</p>
            <p>• Network cable fault</p>
            <p>• Device shutdown</p>
            <p>• Intentional tampering</p>
        </div>
        
        <p style="font-size: 15px; color: #6b7280;">You can investigate this from the dashboard.</p>
        
        <p style="margin-top: 35px; text-align: center; color: #6b7280;">Regards,<br><strong style="color: #1f2937; font-size: 17px;">Cyber Sankalp — Device Monitoring System</strong></p>
    </div>
    <div class="footer">
        <p><strong>cctvvapt@gmail.com</strong></p>
    </div>
</div>
</body>
</html>"""
        
        message = MessageSchema(
            subject="🔵 Notice — CCTV Camera or DVR Offline",
            recipients=[email],
            body=html_content,
            subtype="html"
        )
        fm = FastMail(get_mail_config())
        await fm.send_message(message)
        print(f"✅ Device offline alert sent to {email}")
    except Exception as e:
        print(f"⚠️ Failed: {str(e)}")


async def send_unauthorized_login_alert(
    email: EmailStr,
    name: str,
    device_name: str,
    ip: str,
    username_used: str,
    attacker_ip: str,
    attempt_count: int
):
    """Send unauthorized login alert with intense red styling."""
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head><style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.7; color: #1f2937; background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%); margin: 0; padding: 20px; }}
    .container {{ max-width: 650px; margin: 0 auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,0.4); }}
    .header {{ background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%); color: white; padding: 40px; text-align: center; }}
    .header h1 {{ margin: 0; font-size: 32px; font-weight: 700; text-shadow: 0 3px 6px rgba(0,0,0,0.2); }}
    .content {{ padding: 40px; }}
    .attempt-section {{ background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%); padding: 25px; margin: 20px 0; border-radius: 12px; border-left: 5px solid #dc2626; box-shadow: 0 4px 10px rgba(220,38,38,0.2); }}
    .attempt-section h3 {{ color: #dc2626; margin-top: 0; font-size: 20px; font-weight: 700; }}
    .action-section {{ background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%); padding: 25px; margin: 20px 0; border-radius: 12px; border-left: 5px solid #10b981; }}
    .action-section h3 {{ color: #10b981; margin-top: 0; font-size: 20px; }}
    .footer {{ background: linear-gradient(to right, #f9fafb, #f3f4f6); padding: 25px; text-align: center; color: #6b7280; font-size: 13px; }}
</style></head>
<body>
<div class="container">
    <div class="header">
        <h1>🚨 Unauthorized Login Attempt</h1>
        <p style="margin: 10px 0 0 0; opacity: 0.95; font-size: 16px;">Detected on DVR Panel</p>
    </div>
    <div class="content">
        <p style="font-size: 18px;">Hello <strong style="color: #dc2626; font-size: 20px;">{name}</strong>,</p>
        <p style="font-size: 16px;">A <strong>suspicious login attempt</strong> was detected on your DVR's administrative interface.</p>
        
        <div class="attempt-section">
            <h3>🔐 Attempt Details</h3>
            <p><strong>DVR:</strong> {device_name}</p>
            <p><strong>IP:</strong> {ip}</p>
            <p><strong>Time:</strong> {timestamp}</p>
            <p><strong>Attempted Username:</strong> {username_used}</p>
            <p><strong>Source IP:</strong> {attacker_ip}</p>
            <p><strong>Attempts Count:</strong> {attempt_count}</p>
        </div>
        
        <div class="action-section">
            <h3>🛡 Recommended Action</h3>
            <p>• Change DVR password immediately</p>
            <p>• Review your network firewall settings</p>
            <p>• Enable multi-factor access (if available)</p>
            <p>• Block suspicious IP from router</p>
        </div>
        
        <p style="margin-top: 35px; text-align: center; color: #6b7280;">Your security is our priority.<br>— <strong style="color: #1f2937; font-size: 17px;">Cyber Sankalp SOC Alerting System</strong></p>
    </div>
    <div class="footer">
        <p><strong>cctvvapt@gmail.com</strong></p>
    </div>
</div>
</body>
</html>"""
        
        message = MessageSchema(
            subject="🚨 Unauthorized Login Attempt Detected on DVR Panel",
            recipients=[email],
            body=html_content,
            subtype="html"
        )
        fm = FastMail(get_mail_config())
        await fm.send_message(message)
        print(f"✅ Unauthorized login alert sent to {email}")
    except Exception as e:
        print(f"⚠️ Failed: {str(e)}")


async def send_firmware_update_alert(
    email: EmailStr,
    name: str,
    device_name: str,
    current_fw: str,
    updated_fw: str,
    cve_list: str
):
    """Send firmware update alert with vibrant purple styling."""
    try:
        html_content = f"""
<!DOCTYPE html>
<html>
<head><style>
    body {{ font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.7; color: #1f2937; background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%); margin: 0; padding: 20px; }}
    .container {{ max-width: 650px; margin: 0 auto; background: white; border-radius: 16px; overflow: hidden; box-shadow: 0 20px 60px rgba(0,0,0,0.3); }}
    .header {{ background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%); color: white; padding: 40px; text-align: center; }}
    .header h1 {{ margin: 0; font-size: 32px; font-weight: 700; text-shadow: 0 3px 6px rgba(0,0,0,0.2); }}
    .content {{ padding: 40px; }}
    .device-section {{ background: linear-gradient(135deg, #f5f3ff 0%, #ede9fe 100%); padding: 25px; margin: 20px 0; border-radius: 12px; border-left: 5px solid #8b5cf6; box-shadow: 0 4px 10px rgba(139,92,246,0.2); }}
    .device-section h3 {{ color: #8b5cf6; margin-top: 0; font-size: 20px; font-weight: 700; }}
    .action-section {{ background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%); padding: 25px; margin: 20px 0; border-radius: 12px; border-left: 5px solid #f59e0b; }}
    .action-section h3 {{ color: #f59e0b; margin-top: 0; font-size: 20px; }}
    .footer {{ background: linear-gradient(to right, #f9fafb, #f3f4f6); padding: 25px; text-align: center; color: #6b7280; font-size: 13px; }}
</style></head>
<body>
<div class="container">
    <div class="header">
        <h1>🔧 Important</h1>
        <p style="margin: 10px 0 0 0; opacity: 0.95; font-size: 16px;">Firmware Update Needed to Secure Your CCTV/DVR</p>
    </div>
    <div class="content">
        <p style="font-size: 18px;">Hello <strong style="color: #8b5cf6; font-size: 20px;">{name}</strong>,</p>
        <p style="font-size: 16px;">Your CCTV/DVR device is running <strong>outdated firmware</strong> with known vulnerabilities.</p>
        
        <div class="device-section">
            <h3>📄 Device Details</h3>
            <p><strong>Device:</strong> {device_name}</p>
            <p><strong>Current Firmware:</strong> {current_fw}</p>
            <p><strong>Secure Firmware Version:</strong> {updated_fw}</p>
            <p><strong>CVE Risks:</strong> {cve_list}</p>
        </div>
        
        <div class="action-section">
            <h3>🛠 Action Needed</h3>
            <p>Please update firmware immediately to prevent exploitation.</p>
        </div>
        
        <p style="margin-top: 35px; text-align: center; color: #6b7280;">Regards,<br><strong style="color: #1f2937; font-size: 17px;">Cyber Sankalp Auto-Protect</strong></p>
    </div>
    <div class="footer">
        <p><strong>cctvvapt@gmail.com</strong></p>
    </div>
</div>
</body>
</html>"""
        
        message = MessageSchema(
            subject="🔧 Important — Firmware Update Needed to Secure Your CCTV/DVR",
            recipients=[email],
            body=html_content,
            subtype="html"
        )
        fm = FastMail(get_mail_config())
        await fm.send_message(message)
        print(f"✅ Firmware update alert sent to {email}")
    except Exception as e:
        print(f"⚠️ Failed: {str(e)}")
