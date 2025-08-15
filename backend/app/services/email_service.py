import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import os
import logging

logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_username = os.getenv("SMTP_USERNAME")
        self.smtp_password = os.getenv("SMTP_PASSWORD")
        self.from_email = os.getenv("FROM_EMAIL", self.smtp_username)
        self.app_name = os.getenv("APP_NAME", "Finance Tracker")
        self.frontend_url = os.getenv("FRONTEND_URL", "http://localhost:3000")
        
    def _create_message(self, to_email: str, subject: str, html_body: str, text_body: Optional[str] = None) -> MIMEMultipart:
        """Create email message"""
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = f"{self.app_name} <{self.from_email}>"
        message["To"] = to_email
        
        # Add text version if provided
        if text_body:
            text_part = MIMEText(text_body, "plain")
            message.attach(text_part)
            
        # Add HTML version
        html_part = MIMEText(html_body, "html")
        message.attach(html_part)
        
        return message
    
    def send_email(self, to_email: str, subject: str, html_body: str, text_body: Optional[str] = None) -> bool:
        """Send email using SMTP"""
        if not self.smtp_username or not self.smtp_password:
            logger.warning(f"Email service not configured. Would send to {to_email}: {subject}")
            print(f"📧 Email would be sent to {to_email}")
            print(f"Subject: {subject}")
            print(f"Body: {text_body or html_body}")
            return True
            
        try:
            message = self._create_message(to_email, subject, html_body, text_body)
            
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.smtp_username, self.smtp_password)
                server.sendmail(self.from_email, to_email, message.as_string())
                
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            print(f"❌ Failed to send email to {to_email}: {str(e)}")
            return False
    
    def send_verification_email(self, to_email: str, token: str) -> bool:
        """Send email verification"""
        verification_url = f"{self.frontend_url}/verify-email?token={token}"
        
        subject = f"Verify your {self.app_name} account"
        
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>Verify Your Email</title>
        </head>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #4CAF50;">Welcome to {self.app_name}!</h2>
                
                <p>Thank you for signing up. Please verify your email address to complete your registration.</p>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{verification_url}" 
                       style="background-color: #4CAF50; color: white; padding: 12px 24px; text-decoration: none; border-radius: 4px; display: inline-block;">
                        Verify Email Address
                    </a>
                </div>
                
                <p>If the button doesn't work, you can also copy and paste this link into your browser:</p>
                <p style="word-break: break-all; color: #666;">{verification_url}</p>
                
                <p style="margin-top: 30px; font-size: 14px; color: #666;">
                    This link will expire in 24 hours. If you didn't create an account with {self.app_name}, 
                    please ignore this email.
                </p>
            </div>
        </body>
        </html>
        """
        
        text_body = f"""
        Welcome to {self.app_name}!
        
        Thank you for signing up. Please verify your email address by visiting:
        {verification_url}
        
        This link will expire in 24 hours.
        
        If you didn't create an account with {self.app_name}, please ignore this email.
        """
        
        return self.send_email(to_email, subject, html_body, text_body)
    
    def send_password_reset_email(self, to_email: str, token: str) -> bool:
        """Send password reset email"""
        reset_url = f"{self.frontend_url}/reset-password?token={token}"
        
        subject = f"Reset your {self.app_name} password"
        
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>Reset Your Password</title>
        </head>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #FF9800;">Password Reset Request</h2>
                
                <p>We received a request to reset your password for your {self.app_name} account.</p>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="{reset_url}" 
                       style="background-color: #FF9800; color: white; padding: 12px 24px; text-decoration: none; border-radius: 4px; display: inline-block;">
                        Reset Password
                    </a>
                </div>
                
                <p>If the button doesn't work, you can also copy and paste this link into your browser:</p>
                <p style="word-break: break-all; color: #666;">{reset_url}</p>
                
                <p style="margin-top: 30px; font-size: 14px; color: #666;">
                    This link will expire in 1 hour. If you didn't request a password reset, 
                    please ignore this email or contact support if you have concerns.
                </p>
            </div>
        </body>
        </html>
        """
        
        text_body = f"""
        Password Reset Request
        
        We received a request to reset your password for your {self.app_name} account.
        
        Please visit this link to reset your password:
        {reset_url}
        
        This link will expire in 1 hour.
        
        If you didn't request a password reset, please ignore this email.
        """
        
        return self.send_email(to_email, subject, html_body, text_body)

# Global email service instance
email_service = EmailService()