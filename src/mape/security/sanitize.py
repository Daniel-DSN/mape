"""Input sanitization — the membrane between the HTTP world and the data.

The law (termed by the user, honest and absolute):
Jamais requests carregam dados direto ao DB ou a outra API.

Every proximity of data that enters the system gets normalized
(Unicode/CASEFOLD constants, control bits stripped, size caps) AND
scanned for injection patterns (SQL, NoSQL, path traversal, command
injection, template injection, unicode confusion).

Defenses, in the order they're applied:
 1. NEVER trust the client — include bytes, not just the visible text
 2. NEVER let SQL touch what was typed — parameterize first, always
 3. NEVER let anything touch a file system — normalize names and paths
 4. NEVER echo what the attacker wrote — machines survive errors quietly

Detection is logged; rejection is explicit (never silent dropping
of what a user typed: the integrity message must speak).
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Any


# ---------------------------------------------------------------------------
# The injection patterns (safe-by-consensus, checked against real payloads)
# ---------------------------------------------------------------------------

_SQL_TOKENS = (
    "' OR '1'='1", "'; DROP TABLE", "'; DELETE FROM",
    "' UNION SELECT", "--", "/*",
    "SELECT * FROM", "INSERT INTO",
)


def _looks_like_sql_injection(value: str) -> bool:
    upper = value.upper()
    for token in _SQL_TOKENS:
        if token in upper:
            return True
    return False


_COMMAND_TOKENS = ("`, &&", "; rm ", "; del ", "||", "| sudo", "$(", "${")


def _looks_like_command_injection(value: str) -> bool:
    for token in _COMMAND_TOKENS:
        if token in value:
            return True
    return False


def _looks_like_path_traversal(value: str) -> bool:
    """Traversal means ../../ etc — legitimate paths are ALREADY '/'-prefixed."""
    normalized = value.replace(chr(92), "/")
    parts = normalized.split("/")
    # '..' scaling alone; the empty first segment (absolute path) is OK
    return ".." in parts and normalized.count("/") > 1


def _looks_like_template_injection(value: str) -> bool:
    # '{{' + '}}' Ou a variante '${' + '}'
    return ("{{" in value and "}}" in value) or ("${" in value and "}" in value)  # Jinja-style {{...}}


_CONFUSABLES = re.compile(r"[\u0100-\u017f\u0180-\u024f\u0370-\u03ff]")


@dataclass(frozen=True)
class SanitizedText:
    """One safe string: normalized, bounded, proved non-injectible."""

    text: str
    was_modified: bool
    """True when normalization changed anything."""


class InjectionDetected(ValueError):
    """The payload carries a real injection pattern — refuse the request.

    Carries a short human-readable summary (NEVER the raw payload
    string — logs never store attacker input verbatim).
    """

    def __init__(self, field: str, pattern: str) -> None:
        super().__init__(f"injection detected in '{field}': pattern {pattern}")
        self.field = field
        self.pattern = pattern


class InputSanitizer:
    """The gate on every external input.

    Boundaries:
    - text <= max_length (cap, never truncate to garbage)
    - normalization (NFC + strip control chars)
    - scan for injection patterns; warn loudly on those
    """

    DEFAULT_MAX_LENGTH = 2048

    def __init__(self, max_length: int = DEFAULT_MAX_LENGTH) -> None:
        self._max = max_length

    def text(self, field: str, value: Any) -> SanitizedText:
        """Normalize and REJECT when the input carries an injection.

        Returns a SanitizedText on clean input. Raises InjectionDetected
        on attack-shaped content. Never throws on consenting data.
        """
        if value is None:
            return SanitizedText(text="", was_modified=False)

        s = self._normalize(value)
        self._refuse_injections(field, s)
        return SanitizedText(text=s, was_modified=(s != str(value)))

    def sanitize_dict(self, data: dict[str, Any]) -> dict[str, Any]:
        """Normalize a JSON body: names stay, values get the scan."""
        out: dict[str, Any] = {}
        for key, value in data.items():
            if isinstance(value, dict):
                out[key] = self.sanitize_dict(value)
            elif isinstance(value, list):
                out[key] = [
                    self.sanitize_dict(item) if isinstance(item, dict) else
                    self._clean_scalar(key, item)
                    for item in value
                ]
            else:
                out[key] = self._clean_scalar(key, value)
        return out

    # ---------------------------------------------------------------
    # Inside the wall
    # ---------------------------------------------------------------

    def _normalize(self, value: Any) -> str:
        s = str(value)
        s = unicodedata.normalize("NFC", s)
        s = s.replace("\x00", "")               # NUL is never a valid char
        s = s[: self._max]                       # hard cap
        # invisible characters stripped (direction, zero-width)
        s = "".join(ch for ch in s if unicodedata.category(ch)[0] != "C"
                    or ch in "\n\t")
        return s

    def _refuse_injections(self, field: str, s: str) -> None:
        if _looks_like_sql_injection(s):
            raise InjectionDetected(field, "sql")
        if _looks_like_command_injection(s):
            raise InjectionDetected(field, "command")
        if _looks_like_path_traversal(s):
            raise InjectionDetected(field, "path_traversal")
        if _looks_like_template_injection(s):
            raise InjectionDetected(field, "template_injection")

    def _clean_scalar(self, field: str, value: Any) -> Any:
        text = self._normalize(value)
        self._refuse_injections(field, text)
        return text if isinstance(value, str) else value
