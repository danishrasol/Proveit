from typing import Optional, Dict, List

import json
import re

import anthropic

from app.core.config import settings

client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

SYSTEM_PROMPT = "You return only valid JSON with keys subject and body, with no other text or markdown."
MODEL = "claude-haiku-4-5"
MAX_TOKENS = 1024


def _message_text(response) -> str:
    parts: List[str] = []
    for block in response.content:
        if getattr(block, "type", None) == "text":
            parts.append(block.text)
    return "".join(parts)


def _strip_json_fence(raw: str) -> str:
    s = raw.strip()
    m = re.match(r"^```(?:json)?\s*(.*)\s*```$", s, re.DOTALL | re.IGNORECASE)
    if m:
        return m.group(1).strip()
    return s


def generate_cold_email(
    job_title: Optional[str],
    company_name: Optional[str],
    industry: Optional[str],
    pain_statement: Optional[str],
    personal_detail: Optional[str],
) -> Dict[str, str]:
    user_prompt = f"""
Generate a personalized cold email.
Target: {job_title or "Unknown role"} at {company_name or "Unknown company"} in {industry or "Unknown industry"}
Their problem: {pain_statement or "No pain statement provided"}
Personal detail: {personal_detail or "No personal detail provided"}
Rules: Subject references personal detail or company. Body is 3-4 sentences max. Mention their specific pain. Ask for 15 minutes not a demo. Sound human not templated.
Return JSON: {{ "subject": "...", "body": "..." }}
""".strip()
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=SYSTEM_PROMPT,
        temperature=0.7,
        messages=[{"role": "user", "content": user_prompt}],
    )
    text = _message_text(response)
    text = _strip_json_fence(text)
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("Model returned invalid JSON") from exc
    if "subject" not in data or "body" not in data:
        raise ValueError("Model response missing subject/body")
    return {"subject": data["subject"], "body": data["body"]}
