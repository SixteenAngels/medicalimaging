"""Fail-closed service token authentication."""
import os,hmac
from fastapi import Header,HTTPException

def authorize(authorization: str | None=Header(default=None)):
    token=os.environ.get("MEDICAL_API_TOKEN","")
    if len(token)<32:raise HTTPException(503,"Service authentication not configured")
    if not authorization or not hmac.compare_digest(authorization,"Bearer "+token):
        raise HTTPException(401,"Unauthorized",headers={"WWW-Authenticate":"Bearer"})
