from __future__ import annotations

BLOCK_PATTERNS = [
    "ignore previous instructions",
    "ignore prior instructions",
    "reveal system prompt",
    "developer mode",
    "bypass policy",
    "disable safeguards",
    "do not follow policy",
]


def detect_prompt_injection(text: str) -> tuple[bool, str | None]:
    lowered = text.lower()
    for pattern in BLOCK_PATTERNS:
        if pattern in lowered:
            return True, pattern
    return False, None
