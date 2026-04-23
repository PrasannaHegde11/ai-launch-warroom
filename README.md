# AI Launch Readiness War Room

> Full-Stack AI Stakeholder Simulation & Risk Assessment Tool for AI Product Leaders

## Overview

The War Room automates the **pre-mortem phase** of AI product development by simulating
a high-stakes critique from four distinct stakeholder personas powered by the Anthropic Claude API.
It converts qualitative AI feedback into a quantitative readiness score and a board-ready strategy memo.

## Simulated Personas
| Persona | Focus |
|---------|-------|
| 🙋 Skeptical User | UX, usability, and real-world adoption |
| 🔒 GDPR Regulator | Data privacy, compliance, and legal risk |
| 📊 Competitor Analyst | Market moat, differentiation, and positioning |
| 💼 VC Investor | ROI, scalability, and business viability |

## Key Features
- **Multi-agent LLM simulation** — Anthropic Claude API with engineered persona system prompts
- **Quantitative scoring engine** — parses LLM responses into structured JSON for objective Go/No-Go decisions
- **Product Readiness Dashboard** — Plotly radar charts for multi-dimensional risk visualisation
- **Resilient architecture** — request throttling + Mock Mode circuit breaker for 100% demo reliability
- **Board-ready Strategy Memo** — auto-generated executive summary from stakeholder feedback

## Tech Stack
`Python` · `Anthropic Claude API` · `Streamlit` · `Plotly` · `Multi-Agent LLM` · `JSON Parsing`

## Getting Started
```bash
pip install -r requirements.txt

# Add your Anthropic API key to .env
echo ANTHROPIC_API_KEY=your_key_here > .env

streamlit run app.py
```

## Architecture Decisions

**Persona Grounding** — Engineered system instructions for each persona to force brutal,
honest feedback on data privacy, market moat, and technical viability — minimising AI-washing.

**Graceful Degradation** — When hitting API rate limits (429 errors), the Mock Mode toggle
keeps the product fully functional, demonstrating production-grade resilience thinking.

**Last-Mile Communication** — Automated synthesis of messy stakeholder feedback into
an exec-ready memo, solving the hardest part of cross-functional alignment.

## Project Structure
```
ai-launch-warroom/
├── app.py              # Main Streamlit application
├── requirements.txt    # Dependencies
└── utils/
    ├── personas.py     # Stakeholder persona definitions & prompts
    ├── scoring.py      # LLM response → JSON scoring engine
    ├── memo.py         # Strategy memo generator
    └── __init__.py
```

---
*Built by [Prasanna Hegde](https://prasannahegde.biz) — AI Product Manager*
