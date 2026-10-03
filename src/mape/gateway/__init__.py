"""Gateway — the ONLY code that talks to the network.

Budget + Cache + HTTP client + OAuth. Every request passes through
three guards: cache (skip redundant), budget (fail loud), auth (auto-refresh).
"""

from .budget import BudgetExhausted, RequestBudget
from .response_cache import ResponseCache
from .oauth import OAuthFlow, OAuthCredentials, TokenPair
from .http import GatewayClient, GatewayError, RateLimitError

__all__ = [
    "BudgetExhausted", "RequestBudget",
    "ResponseCache",
    "OAuthFlow", "OAuthCredentials", "TokenPair",
    "GatewayClient", "GatewayError", "RateLimitError",
]
