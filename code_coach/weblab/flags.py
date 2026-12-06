"""The Web Lab's flags: FLAG{...} strings derived from one secret, so the lab site and the API agree without
either storing a list of answers.

The secret lives beside the progress file (weblab.json, made on first use) and is handed to the lab site
process in its environment. A flag is HMAC-SHA256(secret, challenge id), so it cannot be guessed from the
id, and it differs on every install.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets


def new_secret() -> str:
    return secrets.token_hex(16)


def flag(secret: str, challenge_id: str) -> str:
    digest = hmac.new(secret.encode(), challenge_id.encode(), hashlib.sha256).hexdigest()
    return f"FLAG{{{digest[:16]}}}"


def proof_nonce(secret: str) -> str:
    """The token every lab page's alert() hook sends with an XSS proof (see site.py)."""
    return hmac.new(secret.encode(), b"xss-proof", hashlib.sha256).hexdigest()[:20]


def same_flag(given: str, expected: str) -> bool:
    """Forgiving about spaces round it and the case of the letters; never about the digits."""
    return hmac.compare_digest(given.strip().lower().encode(), expected.lower().encode())
