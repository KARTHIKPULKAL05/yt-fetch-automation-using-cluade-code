"""
send_email.py

Sends the generated PowerPoint file as an email attachment using the Gmail API (OAuth2).
Assumes a `token.json` (OAuth token) and `credentials.json` are placed in the project root or
referenced via environment variables.
"""

import os
import base64
from email.message import EmailMessage
from pathlib import Path

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# Paths – adjust if you store credentials elsewhere
CRED_PATH = Path('credentials.json')
TOKEN_PATH = Path('token.json')

# Email configuration – can be overridden via env vars
RECIPIENT = os.getenv('REPORT_RECIPIENT')
SENDER = os.getenv('GMAIL_SENDER')  # Must match authorized user
SUBJECT = os.getenv('REPORT_SUBJECT', 'YouTube AI Automation Trend Report')
BODY = os.getenv('REPORT_BODY', 'Please find attached the latest YouTube trend analysis.')

# Find the latest PPTX in .tmp
PPTX_DIR = Path('.tmp')
pptx_files = sorted(PPTX_DIR.glob('youtube_insights_*.pptx'), key=os.path.getmtime, reverse=True)
if not pptx_files:
    raise FileNotFoundError('No generated PPTX found in .tmp/')
ATTACHMENT_PATH = pptx_files[0]

def load_credentials():
    if not CRED_PATH.exists() or not TOKEN_PATH.exists():
        raise FileNotFoundError('Missing Gmail OAuth credentials or token')
    creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), scopes=['https://www.googleapis.com/auth/gmail.send'])
    return creds

def create_message_with_attachment():
    if not RECIPIENT or not SENDER:
        raise ValueError('RECIPIENT and GMAIL_SENDER environment variables must be set')
    message = EmailMessage()
    message['To'] = RECIPIENT
    message['From'] = SENDER
    message['Subject'] = SUBJECT
    message.set_content(BODY)
    # Attach PPTX
    with ATTACHMENT_PATH.open('rb') as f:
        file_data = f.read()
    maintype, subtype = ('application', 'vnd.openxmlformats-officedocument.presentationml.presentation')
    message.add_attachment(file_data, maintype=maintype, subtype=subtype, filename=ATTACHMENT_PATH.name)
    # Encode for Gmail API
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    return {'raw': raw}

def send_message(service, user_id, message):
    send_result = service.users().messages().send(userId=user_id, body=message).execute()
    print('Message Id:', send_result.get('id'))
    return send_result

def main():
    creds = load_credentials()
    service = build('gmail', 'v1', credentials=creds)
    msg = create_message_with_attachment()
    send_message(service, 'me', msg)

if __name__ == '__main__':
    main()
