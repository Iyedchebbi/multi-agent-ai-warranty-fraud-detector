# Multi-Agent AI Warranty Fraud Detector

An AI-powered warranty claim review and fraud detection app built with **LangGraph**, **OpenRouter**, and **Streamlit**. It evaluates warranty claims against a company policy PDF and recommends whether to approve, reject, or escalate each claim for human-in-the-loop (HITL) review.

**Live Demo (Render):** [https://multi-agent-ai-warranty-fraud-detector.onrender.com/](https://multi-agent-ai-warranty-fraud-detector.onrender.com/)

## How It Works

Each claim passes through a 4-agent sequential pipeline in `agent.py`:

1. **Policy Agent (`policy_agent`)** — Checks coverage against `data/AutoDrive_Warranty_Policy_2025.pdf` based on vehicle type, mileage, warranty days, and covered parts.
2. **Fraud Scoring Agent (`fraud_scoring_agent`)** — Computes a fraud likelihood score between `0` and `1`.
3. **Evidence Collector Agent (`evidence_collector_agent`)** — Extracts policy violations and fraud red flags.
4. **Action Agent (`action_agent`)** — Outputs `Approve Claim`, `Reject Claim`, or `Escalate To HITL` (with a rule-based fallback).

## Project Structure

- `app.py` — Streamlit web dashboard
- `agent.py` — LangGraph 4-agent workflow and claim processor
- `data/` — Sample warranty claims (`warranty_claims.csv`) and policy manual (`AutoDrive_Warranty_Policy_2025.pdf`)
- `pyproject.toml` & `uv.lock` — Python `>=3.14` dependencies managed with `uv`
- `Dockerfile` — Containerized Streamlit setup

## Quick Start

### 1. Clone & install dependencies
```bash
git clone https://github.com/Iyedchebbi/multi-agent-ai-warranty-fraud-detector.git
cd multi-agent-ai-warranty-fraud-detector
uv sync
```

### 2. Configure environment variables
Copy `.env.example` to `.env` and add your OpenRouter API key:
```bash
cp .env.example .env
```
```env
OPENROUTER_API_KEY="your_openrouter_api_key_here"
```

### 3. Run the app
```bash
uv run streamlit run app.py
```

### Run with Docker (optional)
```bash
docker build -t warranty-fraud-detector .
docker run -p 8501:8501 --env-file .env warranty-fraud-detector
```

### Deploy on Render
This project is deployed on **Render** using the included `Dockerfile`:
- **Runtime:** Docker
- **Environment Variables:** `OPENROUTER_API_KEY` and `PORT=8501`
- **Live URL:** [https://multi-agent-ai-warranty-fraud-detector.onrender.com/](https://multi-agent-ai-warranty-fraud-detector.onrender.com/)