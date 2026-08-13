<div align="center">

### Multi-Agent AI Research System

*Search. Read. Write. Critique. Automated end-to-end research, powered by collaborating AI agents.*

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![LangChain](https://img.shields.io/badge/LangChain-Orchestration-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)](https://www.langchain.com/)
[![Gemini](https://img.shields.io/badge/Google_Gemini-Reasoning-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![Tavily](https://img.shields.io/badge/Tavily-Web_Search-8A2BE2?style=for-the-badge)](https://tavily.com/)

 
[![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=flat-square)]()
[![Made with](https://img.shields.io/badge/Made%20with-❤️-red?style=flat-square)]()

</div>

---

## 📌 Overview

**ResearchMind** is a Streamlit-based research assistant where four specialized AI agents collaborate to turn a single topic into a polished, source-backed research report — automatically.

Give it a topic, and it will:

| Step | Agent / Chain | What it does |
|:---:|---|---|
| 1️⃣ | **Search Agent** | Finds recent, reliable information from the live web via Tavily |
| 2️⃣ | **Reader Agent** | Selects the most relevant URL and scrapes its full content |
| 3️⃣ | **Writer Chain** | Synthesizes everything into a structured report with real sources |
| 4️⃣ | **Critic Chain** | Reviews the report and returns a score + actionable feedback |

The result: a clean, structured, source-linked report — plus an honest critique — in one run.

---

## 🧭 Pipeline Flow

```mermaid
flowchart LR
    A([👤 User enters topic]) --> B[🔍 Search Agent<br/>Tavily web search]
    B --> C[📖 Reader Agent<br/>Scrapes top URL]
    C --> D[✍️ Writer Chain<br/>Drafts structured report]
    D --> E[🧐 Critic Chain<br/>Scores & reviews]
    E --> F([📄 Final Report + Feedback])

    style A fill:#7c6fee,stroke:#4f46e5,color:#fff
    style B fill:#22d3ee,stroke:#0e7490,color:#000
    style C fill:#22d3ee,stroke:#0e7490,color:#000
    style D fill:#7c6fee,stroke:#4f46e5,color:#fff
    style E fill:#34d399,stroke:#059669,color:#000
    style F fill:#f59e0b,stroke:#b45309,color:#000
```

---

## ✨ Features

- 🔎 **Live web search** — real-time results via the Tavily API
- 📄 **Deep content scraping** — pulls full article text, strips scripts/nav/footer noise
- ✍️ **Structured report generation** — Introduction, Key Findings, Conclusion, Sources
- 🧐 **Automated critique** — a dedicated critic agent scores and reviews the draft
- 🔗 **Guaranteed real source URLs** — deterministically extracted, not left to model memory
- 🎨 **Polished Streamlit dashboard** — live pipeline status, glassmorphic UI, downloadable reports
- 🖥️ **CLI mode included** — run the full pipeline from the terminal via `pipeline.py`

---

## 🛠️ Tech Stack

<div align="center">

| Layer | Technology |
|---|---|
| **UI** | Streamlit |
| **Orchestration** | LangChain (`create_agent`, chains) |
| **LLM** | Google Gemini API (`langchain-google-genai`) |
| **Web Search** | Tavily Python SDK |
| **Scraping** | BeautifulSoup4 + Requests |
| **Config** | python-dotenv |
| **Language** | Python 3.10+ |

</div>

---

## 📂 Project Structure

```text
Multi Agent Research Sys/
├── app.py              # Streamlit application — UI and live orchestration
├── agents.py           # Gemini model setup, agents, prompts, and chains
├── tools.py            # Tavily search tool and URL scraper tool
├── pipeline.py         # Terminal (CLI) version of the research pipeline
├── requirements.txt    # Python dependencies
├── .env                # Local API keys and config  (never committed)
├── .env.example        # Template showing required env vars
├── .gitignore          # Git ignore rules
└── README.md           # Project documentation
```

---

## ⚙️ How It Works

<details>
<summary><b>1. LLM & agent setup</b> — <code>agents.py</code></summary>
<br>

Configures the Gemini model and builds every agent/chain used by the pipeline:

- `build_search_agent()`
- `build_reader_agent()`
- `writer_chain`
- `critic_chain`

</details>

<details>
<summary><b>2. Search tool</b> — <code>web_search</code></summary>
<br>

Uses Tavily to fetch recent, relevant results — title, URL, and snippet content per result.

</details>

<details>
<summary><b>3. Reader tool</b> — <code>scrape_url</code></summary>
<br>

Downloads page content and strips non-essential HTML (`<script>`, `<style>`, `<nav>`, `<footer>`, etc.) so the model reads clean article text.

</details>

<details>
<summary><b>4. Writer step</b></summary>
<br>

Produces a structured report:

- Introduction
- Key Findings *(minimum 3, well-explained)*
- Conclusion
- Sources *(real URLs, deterministically guaranteed)*

</details>

<details>
<summary><b>5. Critic step</b></summary>
<br>

Reviews the draft in a fixed format:

- Score *(X/10)*
- Strengths
- Areas to Improve
- One-line verdict

</details>

<details>
<summary><b>6. UI layer</b> — <code>app.py</code></summary>
<br>

Renders the dashboard, tracks live pipeline status per agent, and displays the final report, critique, and raw intermediate outputs.

</details>

---

## 🔑 Environment Variables

Create a `.env` file in the project root (see `.env.example` for a template):

```env
TAVILY_API_KEY=your_tavily_key
GEMINI_API_KEY=your_google_gemini_key
GOOGLE_MODEL=gemini-3.5-flash-lite
```

| Variable | Required | Notes |
|---|:---:|---|
| `TAVILY_API_KEY` | ✅ | Powers the web search tool |
| `GEMINI_API_KEY` *(or `GOOGLE_API_KEY`)* | ✅ | Either name is accepted |
| `GOOGLE_MODEL` *(or `GEMINI_MODEL`)* | optional | Overrides the default Gemini model — useful since Google periodically retires model versions |

> ⚠️ **Never commit your `.env` file.** It's already excluded via `.gitignore`.

---

## 🚀 Getting Started

### 1. Clone & enter the project

```bash
git clone https://github.com/your-username/Multi-Agent-Research.git
cd "Multi Agent Research Sys"
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate it

**Windows**
```bash
venv\Scripts\activate
```

**macOS / Linux**
```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Add your API keys

```bash
cp .env.example .env
# then edit .env with your real keys
```

---

## ▶️ Running the App

**Streamlit dashboard (recommended):**

```bash
streamlit run app.py
```

Then open the URL shown in the terminal — typically:

```text
http://localhost:8501
```

**Command-line pipeline:**

```bash
python pipeline.py
```

Prompts for a topic and runs the full workflow directly in the terminal.

---

## 📦 Key Dependencies

```
streamlit
langchain
langchain-google-genai
tavily-python
beautifulsoup4
requests
python-dotenv
```

Full pinned versions are listed in [`requirements.txt`](./requirements.txt).

---

## 🗒️ Notes

- This project depends on **live external APIs** (Tavily + Gemini) — both require valid keys.
- Gemini model availability changes over time; if a model 404s, update `GOOGLE_MODEL` in `.env`.
- Intended for research assistance — **verify factual claims** before treating output as authoritative.

---

## 💡 Example Use Cases

- 📚 Quickly researching an unfamiliar topic
- 📰 Summarizing recent developments in a field
- 📝 Drafting a report with linked, real sources
- 🤖 Studying a practical multi-agent LLM architecture

 


<div align="center">

**Built with LangChain, Gemini, Tavily, and Streamlit.**

*A practical example of combining LLM reasoning, external tools, and a modern UI into a working multi-agent research system.*

</div>
