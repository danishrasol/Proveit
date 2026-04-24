from typing import Optional

import base64
import html
from email.mime.text import MIMEText

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build

from app.core.config import settings

SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly",
]


def create_oauth_flow(redirect_uri: str) -> Flow:
    config = {
        "web": {
            "client_id": settings.gmail_client_id,
            "client_secret": settings.gmail_client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
        }
    }
    flow = Flow.from_client_config(config, scopes=SCOPES, redirect_uri=redirect_uri)
    return flow


def get_auth_url(redirect_uri: str, state: Optional[str] = None) -> str:
    flow = create_oauth_flow(redirect_uri)
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
        state=state,
    )
    return auth_url


def exchange_code_for_refresh_token(code: str, redirect_uri: str) -> str:
    flow = create_oauth_flow(redirect_uri)
    flow.fetch_token(code=code)
    creds = flow.credentials
    if not creds.refresh_token:
        raise ValueError("No refresh token returned by Gmail OAuth")
    return creds.refresh_token


def _gmail_client(refresh_token: str):
    creds = Credentials(
        None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.gmail_client_id,
        client_secret=settings.gmail_client_secret,
        scopes=SCOPES,
    )
    creds.refresh(Request())
    return build("gmail", "v1", credentials=creds)


def send_email(
    refresh_token: str, to_email: str, subject: str, body: str, tracking_pixel_url: Optional[str] = None
) -> str:
    service = _gmail_client(refresh_token)
    safe_body = html.escape(body).replace("\n", "<br>")
    html_content = f"<html><body><p>{safe_body}</p>"
    if tracking_pixel_url:
        html_content += f'<img src="{tracking_pixel_url}" width="1" height="1" alt="" />'
    html_content += "</body></html>"
    message = MIMEText(html_content, "html")
    message["to"] = to_email
    message["subject"] = subject
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
    result = service.users().messages().send(userId="me", body={"raw": raw}).execute()
    return result["id"]


def check_reply_exists(refresh_token: str, recipient_email: str) -> Optional[str]:
    service = _gmail_client(refresh_token)
    query = f"from:{recipient_email} newer_than:30d"
    result = service.users().messages().list(userId="me", q=query, maxResults=1).execute()
    messages = result.get("messages", [])
    if not messages:
        return None
    msg = (
        service.users()
        .messages()
        .get(userId="me", id=messages[0]["id"], format="snippet")
        .execute()
    )
    return msg.get("snippet")
