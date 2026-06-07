"""Smoke test — Receipt attached to agent/crew, BudgetExceeded fires when envelope hit."""
from burnstop import BudgetExceeded
from burnstop_crewai import gate_agent, gate_crew, BurnstopCrewMiddleware


class FakeLLM:
    def generate(self, *args, **kwargs): return "response"


class FakeAgent:
    def __init__(self): self.llm = FakeLLM()


class FakeCrew:
    def __init__(self): self.agents = [FakeAgent(), FakeAgent()]


def test_gate_agent_attaches_receipt():
    a = FakeAgent()
    a = gate_agent(a, budget_envelope_usd=5.00)
    assert hasattr(a, "_burnstop_receipt")
    assert a._burnstop_receipt.budget_envelope_usd == 5.00


def test_gate_agent_fires():
    a = FakeAgent()
    a = gate_agent(a, budget_envelope_usd=0.001)
    try:
        a.llm.generate("a" * 8000)
        raised = False
    except BudgetExceeded:
        raised = True
    assert raised


def test_gate_crew_shares_receipt():
    c = FakeCrew()
    c = gate_crew(c, budget_envelope_usd=5.00)
    r = c._burnstop_receipt
    for a in c.agents:
        assert a._burnstop_receipt is r
