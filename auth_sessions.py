"""Process-local, single-use authorization for bounded host operations."""

from collections.abc import Callable
from dataclasses import dataclass
import secrets
from threading import Lock
from time import monotonic

from .security import Scope


@dataclass(frozen=True, slots=True, repr=False)
class _Attempt:
    scope: Scope
    deadline: float


class Sessions:
    """One pending operation per profile and provider, even across accounts.

    Shared by handlers within one process. A new instance accepts no earlier
    completions. This fence cannot stop an autonomous provider process writing
    credentials or coordinate other gateway processes. Such flows must stay
    disabled until native host cancellation and write semantics are qualified.
    """

    def __init__(self, *, ttl: int = 300, limit: int = 64,
                 clock: Callable[[], float] = monotonic):
        if type(ttl) is not int or not 1 <= ttl <= 900:
            raise ValueError("Invalid attempt lifetime")
        if type(limit) is not int or not 1 <= limit <= 1024:
            raise ValueError("Invalid attempt limit")
        self._ttl = ttl
        self._limit = limit
        self._clock = clock
        self._lock = Lock()
        self._pending: dict[str, _Attempt] = {}

    def begin(self, scope: Scope | None) -> str | None:
        """Return an opaque ID only for a newly authorized attempt."""
        if not isinstance(scope, Scope):
            return None
        with self._lock:
            now = self._clock()
            self._pending = {key: item for key, item in self._pending.items()
                             if item.deadline > now}
            if len(self._pending) >= self._limit:
                return None
            if any(item.scope.profile == scope.profile and
                   item.scope.provider == scope.provider
                   for item in self._pending.values()):
                return None
            key = secrets.token_urlsafe(24)
            self._pending[key] = _Attempt(scope, now + self._ttl)
            return key

    def active(self, scope: Scope | None, attempt_id: str) -> bool:
        """Workers must also bound each wait and check this before polling."""
        with self._lock:
            item = self._pending.get(attempt_id)
            return bool(item and item.scope == scope and self._clock() < item.deadline)

    def cancel(self, scope: Scope | None, attempt_id: str) -> bool:
        with self._lock:
            item = self._pending.get(attempt_id)
            if not item or item.scope != scope:
                return False
            del self._pending[attempt_id]
            return self._clock() < item.deadline

    def commit(self, attempt_id: str, resolve_scope: Callable[[], Scope | None],
               write: Callable[[], bool]) -> bool:
        """Consume a correlated host completion once, including on failure.

        Only a trusted worker may supply the original attempt ID and matching
        result. resolve_scope must reauthorize against current host state.
        write must perform only a bounded synchronous conditional commit for
        that result, with no polling, network waits or calls back into Sessions.
        """
        with self._lock:
            item = self._pending.get(attempt_id)
            if not item or self._clock() >= item.deadline:
                return False
        try:
            current = resolve_scope()
        except Exception:
            current = None
        # Allow cancellation during resolution. Serialize final consumption and
        # commit so a successful cancellation can never be followed by a write.
        with self._lock:
            if self._pending.pop(attempt_id, None) is not item:
                return False
            if current != item.scope or self._clock() >= item.deadline:
                return False
            try:
                return write() is True
            except Exception:
                # Host exceptions can carry authentication material.
                return False
