#!/usr/bin/env bash
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MCPORTER_CONFIG="${SKILL_DIR}/assets/mcporter.json"

if [[ ! -f "$MCPORTER_CONFIG" ]]; then
    echo "ERROR: Missing mcporter config at ${MCPORTER_CONFIG}" >&2
    exit 1
fi

HAS_MCPORTER=0
if command -v mcporter >/dev/null 2>&1; then
    HAS_MCPORTER=1
fi

PATENT_SEARCH_MODE="builtin"
if [[ "$HAS_MCPORTER" -eq 1 && -n "${SERPAPI_API_KEY:-}" ]]; then
    PATENT_SEARCH_MODE="mcporter"
fi

EXA_AVAILABLE=0
if [[ "$HAS_MCPORTER" -eq 1 && -n "${EXA_API_KEY:-}" ]]; then
    EXA_AVAILABLE=1
fi

printf 'SKILL_DIR=%s\n' "$SKILL_DIR"
printf 'MCPORTER_CONFIG=%s\n' "$MCPORTER_CONFIG"
printf 'PATENT_SEARCH_MODE=%s\n' "$PATENT_SEARCH_MODE"
printf 'EXA_AVAILABLE=%d\n' "$EXA_AVAILABLE"
