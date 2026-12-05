import base64
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

import jwt
from jwt import PyJWKClient

ROOT = Path(__file__).resolve().parents[1]
EMAIL_CLAIMS = ("email", "primary_email_address", "email_address")


def publishable_key():
    """Read the same publishable key the browser uses."""
    config = (ROOT / "static" / "js" / "clerk-config.js").read_text(encoding="utf-8")
    match = re.search(r"pk_(?:test|live)_[A-Za-z0-9+/=_-]+", config)
    return match.group(0) if match else ""


def frontend_api_host(key):
    """The Clerk frontend API host is the base64 payload of the publishable key."""
    payload = key.split("_")[2]
    padded = payload + "=" * (-len(payload) % 4)
    return base64.b64decode(padded).decode().rstrip("$")


def claim_email(claims):
    """Return an email stored in the signed session token, if Clerk included one."""
    if not isinstance(claims, dict):
        return None
    for name in EMAIL_CLAIMS:
        value = claims.get(name)
        if isinstance(value, str) and "@" in value:
            return value
    return None


def verified_claims(session_token, host):
    """Check the session token's signature and return its claims."""
    jwks = PyJWKClient(f"https://{host}/.well-known/jwks.json")
    signing_key = jwks.get_signing_key_from_jwt(session_token)
    try:
        return jwt.decode(
            session_token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=f"https://{host}",
            options={"verify_aud": False},
            leeway=30,
        )
    except jwt.InvalidIssuerError:
        return jwt.decode(
            session_token,
            signing_key.key,
            algorithms=["RS256"],
            options={"verify_aud": False, "verify_iss": False},
            leeway=30,
        )


def user_email_from_body(body):
    """Read the primary email from a Clerk user payload."""
    user = body.get("response", body) if isinstance(body, dict) else None
    if not isinstance(user, dict):
        return None

    primary = user.get("primary_email_address")
    if isinstance(primary, dict):
        address = primary.get("email_address") or primary.get("emailAddress")
        if address:
            return address

    emails = user.get("email_addresses") or user.get("emailAddresses") or []
    primary_id = user.get("primary_email_address_id") or user.get("primaryEmailAddressId")
    for email in emails:
        if not isinstance(email, dict):
            continue
        address = email.get("email_address") or email.get("emailAddress")
        if email.get("id") == primary_id and address:
            return address
    for email in emails:
        if isinstance(email, dict):
            address = email.get("email_address") or email.get("emailAddress")
            if address:
                return address
    return None


def email_from_frontend_api(session_token, host):
    """Ask Clerk's frontend API which user this session belongs to."""
    request = urllib.request.Request(
        f"https://{host}/v1/me",
        headers={
            "Authorization": f"Bearer {session_token}",
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return user_email_from_body(json.load(response)), response.status
    except urllib.error.HTTPError as error:
        return None, error.code
    except (urllib.error.URLError, json.JSONDecodeError, TimeoutError):
        return None, 0


def clerk_identity(session_token):
    """Verify a Clerk session token and return its user id and email, if known.

    The email is only returned when Clerk signed it into the token or confirmed
    it through the user endpoint. Otherwise the caller can supply the email
    already loaded for this same user id.
    """
    key = publishable_key()
    host = frontend_api_host(key) if key else ""
    if not host or not session_token:
        return None

    try:
        claims = verified_claims(session_token, host)
    except jwt.PyJWTError:
        return None

    user_id = claims.get("sub")
    if not isinstance(user_id, str) or not user_id:
        return None

    email = claim_email(claims) or email_from_frontend_api(session_token, host)[0]
    return {"user_id": user_id, "email": email}
