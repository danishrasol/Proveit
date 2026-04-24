import base64
import json

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.deps import get_current_user
from app.models.user import User
from app.schemas.gmail import GmailAuthOut, GmailCallbackIn
from app.services.gmail_service import exchange_code_for_refresh_token, get_auth_url

router = APIRouter(prefix="/gmail", tags=["gmail"])

REDIRECT_URI = f"{settings.app_base_url}/gmail/callback"


def _encode_state(user_id) -> str:
    payload = json.dumps({"sub": str(user_id)}).encode()
    return base64.urlsafe_b64encode(payload).decode()


def _decode_state(state: str) -> str:
    try:
        data = json.loads(base64.urlsafe_b64decode(state.encode()).decode())
        return data["sub"]
    except Exception as exc:
        raise ValueError("Invalid state") from exc


@router.post("/auth", response_model=GmailAuthOut)
def gmail_auth(current_user: User = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")
    state = _encode_state(current_user.id)
    return GmailAuthOut(auth_url=get_auth_url(REDIRECT_URI, state=state))


@router.post("/callback")
def gmail_callback_post(
    payload: GmailCallbackIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        refresh_token = exchange_code_for_refresh_token(payload.code, REDIRECT_URI)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    current_user.gmail_refresh_token = refresh_token
    db.commit()
    return {"message": "Gmail connected"}


@router.get("/callback")
def gmail_callback_get(
    code: str = Query(...),
    state: str = Query(...),
    db: Session = Depends(get_db),
):
    try:
        user_id = _decode_state(state)
        refresh_token = exchange_code_for_refresh_token(code, REDIRECT_URI)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.gmail_refresh_token = refresh_token
    db.commit()
    return {"message": "Gmail connected"}
