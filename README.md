# burnstop-crewai

> CrewAI adapter for [burnstop](https://github.com/santicalderon/burnstop) — pre-flight budget gate per agent or per crew.

```bash
pip install burnstop-crewai
```

```python
from crewai import Agent, Crew
from burnstop_crewai import gate_agent, gate_crew

# Per-agent budget:
researcher = gate_agent(
    Agent(role="researcher", ...),
    budget_envelope_usd=2.00,
)

# Per-crew shared budget across all agents:
crew = gate_crew(Crew(agents=[a, b, c]), budget_envelope_usd=10.00)
crew.kickoff()  # raises burnstop.BudgetExceeded if total envelope hit
```

## Why

CrewAI's existing `max_iter` only counts agent reasoning loops, not $. The four documented
runaway incidents (Replit, LangChain A2A $47K, LangGraph weekend $4.2K, PocketOS) all share
the missing-USD-envelope shape. This adapter composes with CrewAI's iter limits as
defense-in-depth.

MIT licensed.
