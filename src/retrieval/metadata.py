from __future__ import annotations

import re
from typing import Any

AML_KYC_TERMS = {"aml", "kyc", "sanctions", "pep", "suspicious", "beneficial owner"}
PRIVACY_TERMS = {"pii", "privacy", "gdpr", "ccpa", "retention", "consent"}


def extract_metadata(text: str, base_metadata: dict[str, Any] | None = None) -> dict[str, Any]:
    metadata: dict[str, Any] = dict(base_metadata or {})
    lowered = text.lower()

    tokens = set(re.findall(r"[a-zA-Z0-9_]+", lowered))
    metadata["contains_aml_kyc"] = bool(AML_KYC_TERMS.intersection(tokens))
    metadata["contains_privacy"] = bool(PRIVACY_TERMS.intersection(tokens))
    metadata["text_length"] = len(text)

    if "effective_date" not in metadata:
        metadata["effective_date"] = "unknown"
    if "policy_family" not in metadata:
        metadata["policy_family"] = "general_ops"
    if "jurisdiction" not in metadata:
        metadata["jurisdiction"] = "US"
    return metadata
