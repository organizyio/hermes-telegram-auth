"""Authorize a trusted Hermes SessionSource against host-resolved ownership."""

from dataclasses import dataclass
import re


@dataclass(frozen=True, slots=True, repr=False)
class Scope:
    """Non-secret binding for one operation. Never populate from command text."""

    actor_id: str
    chat_id: str
    profile: str
    provider: str
    target_id: str


def _telegram_id(value: object) -> str | None:
    if type(value) is int and 0 < value < 2**52:
        return str(value)
    if type(value) is str and re.fullmatch(r"[1-9][0-9]{0,15}", value):
        if int(value) < 2**52:
            return value
    return None


def _identifier(value: object) -> bool:
    return (type(value) is str and value not in (".", "..")
            and re.fullmatch(r"[a-zA-Z0-9_.:@-]{1,128}", value) is not None)


def private_sender(source: object) -> str | None:
    """Check the Telegram DM envelope. This alone grants no account access."""
    platform = getattr(source, "platform", None)
    if getattr(platform, "value", platform) != "telegram":
        return None
    if getattr(source, "chat_type", None) not in ("dm", "private"):
        return None
    if any(getattr(source, flag, False) for flag in (
        "is_bot", "shared_session", "profile_route_rejected",
        "delivered_via_upstream_relay", "detached_route", "parent_chat_id",
    )):
        return None

    actor = _telegram_id(getattr(source, "user_id", None))
    chat = _telegram_id(getattr(source, "chat_id", None))
    if not actor or actor != chat:
        return None
    return actor


def authorize(
    source: object, *, owner_id: object, active_profile: str | None,
    provider: str, target_id: str | None,
) -> Scope | None:
    """Call only with trusted context from a qualified host.

    Resolve one owner for the effective profile and one isolated host target
    before calling. Pass None for unresolved or ambiguous values. A route label
    can veto a conflicting profile but cannot establish the effective profile.
    """
    actor = private_sender(source)
    if not actor or actor != _telegram_id(owner_id):
        return None
    if provider not in ("chatgpt", "claude"):
        return None
    if not _identifier(active_profile) or not _identifier(target_id):
        return None
    if getattr(source, "profile", None) not in (None, active_profile):
        return None
    return Scope(actor, actor, active_profile, provider, target_id)
