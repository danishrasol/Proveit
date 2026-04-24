from typing import Any, Dict, List

from datetime import datetime, timezone

from app.models.campaign import Campaign
from app.models.prospect import Prospect


def compute_campaign_stats(campaign: Campaign, prospects: List[Prospect]) -> Dict[str, Any]:
    sent = sum(1 for p in prospects if p.sent_at is not None)
    opened = sum(1 for p in prospects if p.opened_at is not None)
    replies = sum(1 for p in prospects if p.replied_at is not None)
    reply_rate = (replies / sent * 100) if sent else 0.0
    days_remaining = max((campaign.ends_at - datetime.now(timezone.utc)).days, 0)
    return {
        "emails_sent": sent,
        "opened": opened,
        "replies": replies,
        "reply_rate": round(reply_rate, 2),
        "days_remaining": days_remaining,
    }


def build_results_payload(prospects: List[Prospect]) -> Dict[str, Any]:
    total_sent = sum(1 for p in prospects if p.sent_at is not None)
    total_opened = sum(1 for p in prospects if p.opened_at is not None)
    total_replies = sum(1 for p in prospects if p.replied_at is not None)
    reply_rate = (total_replies / total_sent * 100) if total_sent else 0.0
    open_rate = (total_opened / total_sent * 100) if total_sent else 0.0
    baseline = 5.0
    delta = round(reply_rate - baseline, 2)
    comparison = f"{delta:+}% vs 5% baseline"
    next_steps = [
        "Double down on prospects with strongest personal-detail hooks.",
        "Rewrite low-performing subject lines with sharper specificity.",
        "Send follow-ups to unopened emails after 72 hours.",
    ]
    proof_text = (
        f"Sent {total_sent} emails in this 14-day sprint, reached {total_opened} opens and "
        f"{total_replies} replies ({round(reply_rate, 2)}% reply rate)."
    )
    return {
        "total_sent": total_sent,
        "total_opened": total_opened,
        "total_replies": total_replies,
        "reply_rate": round(reply_rate, 2),
        "open_rate": round(open_rate, 2),
        "baseline_comparison": comparison,
        "next_steps": next_steps,
        "proof_text": proof_text,
    }
