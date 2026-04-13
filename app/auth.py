from __future__ import annotations

from dataclasses import dataclass, field

from nicegui import app


GUEST_USER_ID = -1


@dataclass
class SessionUser:
    user_id: int = GUEST_USER_ID
    username: str = "Vendég"

    @property
    def is_guest(self) -> bool:
        return self.user_id == GUEST_USER_ID


def get_current_user() -> SessionUser:
    """Return the current session user (or guest)."""
    storage = app.storage.user
    uid = storage.get("user_id", GUEST_USER_ID)
    uname = storage.get("username", "Vendég")
    return SessionUser(user_id=uid, username=uname)


def login_user(user_id: int, username: str) -> None:
    storage = app.storage.user
    storage["user_id"] = user_id
    storage["username"] = username


def logout_user() -> None:
    storage = app.storage.user
    storage["user_id"] = GUEST_USER_ID
    storage["username"] = "Vendég"
