"""thoughtshift — a feedback-loop reading recommender."""

__version__ = "0.1.0"

from .vault import DailyRead, find_vault, read_vault, recent_picks
from .render import (
    build_ratings_table,
    load_prompt,
    render_recommender,
    render_scan,
)
from .verify import VerificationResult, verify_url, write_back_verification

__all__ = [
    "__version__",
    "DailyRead",
    "find_vault",
    "read_vault",
    "recent_picks",
    "build_ratings_table",
    "load_prompt",
    "render_recommender",
    "render_scan",
    "VerificationResult",
    "verify_url",
    "write_back_verification",
]
