"""The YouTube logins of the channels, kept in logins.json on the autopost-state branch.

The repository is public, so each login is encrypted with a key made from the Google client
secret, which only GitHub Actions secrets hold. A login is also useless without that secret.
"""

import base64
import hashlib
import json
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken


def box(client_secret):
    key = hashlib.sha256(b"autopost logins v1:" + client_secret.encode()).digest()
    return Fernet(base64.urlsafe_b64encode(key))


def load(file):
    file = Path(file)
    return json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}


def add(file, name, channel_id, title, token, client_secret):
    logins = load(file)
    locked = box(client_secret).encrypt(token.encode()).decode()
    logins[name] = {"channel_id": channel_id, "title": title, "login": locked}
    Path(file).write_text(json.dumps(logins, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def token_of(login, client_secret):
    """None when the client secret was changed after this login was made."""
    try:
        return box(client_secret).decrypt(login["login"].encode()).decode()
    except InvalidToken:
        return None
