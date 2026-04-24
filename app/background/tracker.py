import asyncio
from datetime import datetime, timezone

from app.core.database import SessionLocal
from app.models.campaign import Campaign
from app.models.prospect import Prospect
from app.models.user import User
from app.services.gmail_service import check_reply_exists


def sync_opens_and_replies_once() -> None:
    db = SessionLocal()
    try:
        prospects = db.query(Prospect).filter(Prospect.sent_at.isnot(None)).all()
        for prospect in prospects:
            campaign = db.query(Campaign).filter(Campaign.id == prospect.campaign_id).first()
            if not campaign:
                continue
            user = db.query(User).filter(User.id == campaign.user_id).first()
            if not user or not user.gmail_refresh_token:
                continue

            if prospect.opened_at is None:
                # Gmail API does not expose true open tracking; mark as opened
                # once a reply is detected, or leave null if no signal exists.
                pass

            if prospect.replied_at is None:
                snippet = check_reply_exists(user.gmail_refresh_token, prospect.email)
                if snippet:
                    prospect.replied_at = datetime.now(timezone.utc)
                    prospect.reply_text = snippet
                    prospect.status = "replied"
        db.commit()
    finally:
        db.close()


async def run_tracker_forever():
    while True:
        try:
            sync_opens_and_replies_once()
        except Exception:
            # Keep the loop alive even if one sync cycle fails.
            pass
        await asyncio.sleep(60 * 60 * 6)
