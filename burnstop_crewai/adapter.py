"""CrewAI adapter — gates LLM calls through burnstop Receipt.

Two patterns supported:
  1. wrap an Agent to install a per-agent receipt
  2. wrap a Crew to install a per-crew (shared) receipt
"""
from __future__ import annotations
from typing import Any, Optional
from burnstop import Receipt, BudgetExceeded

__all__ = ["gate_agent", "gate_crew", "BurnstopCrewMiddleware"]


def gate_agent(agent: Any, budget_envelope_usd: float = 5.00,
               model: str = "claude-3-5-sonnet") -> Any:
    """Attach a burnstop Receipt to the agent's llm.

    Agent's underlying LLM is monkey-patched so each generate call checks first.
    Idempotent — re-gating returns the original agent with a new receipt.
    """
    receipt = Receipt(budget_envelope_usd=budget_envelope_usd, model=model)
    agent._burnstop_receipt = receipt
    if hasattr(agent, "llm") and hasattr(agent.llm, "generate"):
        original = agent.llm.generate
        def wrapped(*args, **kwargs):
            # rough input chars from positional args
            in_chars = sum(len(str(a)) for a in args)
            receipt.check(input_tokens=in_chars // 4, max_output=1024)
            return original(*args, **kwargs)
        agent.llm.generate = wrapped
    return agent


def gate_crew(crew: Any, budget_envelope_usd: float = 10.00,
              model: str = "claude-3-5-sonnet") -> Any:
    """Install a shared Receipt across all agents in a crew."""
    receipt = Receipt(budget_envelope_usd=budget_envelope_usd, model=model)
    crew._burnstop_receipt = receipt
    for agent in getattr(crew, "agents", []) or []:
        agent._burnstop_receipt = receipt
        if hasattr(agent, "llm") and hasattr(agent.llm, "generate"):
            original = agent.llm.generate
            def wrapped(*args, _r=receipt, _o=original, **kwargs):
                in_chars = sum(len(str(a)) for a in args)
                _r.check(input_tokens=in_chars // 4, max_output=1024)
                return _o(*args, **kwargs)
            agent.llm.generate = wrapped
    return crew


class BurnstopCrewMiddleware:
    """Manually-managed shared Receipt for advanced flows."""

    def __init__(self, budget_envelope_usd: float = 10.00,
                 model: str = "claude-3-5-sonnet"):
        self.receipt = Receipt(budget_envelope_usd=budget_envelope_usd, model=model)

    def check(self, *, input_tokens: int, max_output: int = 1024):
        self.receipt.check(input_tokens=input_tokens, max_output=max_output)

    @property
    def spent_usd(self) -> float:
        return self.receipt.spent_usd
