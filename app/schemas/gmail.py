from pydantic import BaseModel


class GmailAuthOut(BaseModel):
    auth_url: str


class GmailCallbackIn(BaseModel):
    code: str
