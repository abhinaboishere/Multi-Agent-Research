# Multi-Agent Research System

A Streamlit-based research assistant that searches the web, extracts source information, scrapes the most relevant pages, writes a structured research report, and critiques the result using a multi-agent AI workflow.

This project combines:
- LangChain agents for orchestration
- Google Gemini for reasoning and content generation
- Tavily for live web search
- BeautifulSoup and requests for web scraping
- Streamlit for the user interface

## Overview

The app allows a user to enter a topic and then runs a research pipeline:

1. A search agent finds recent and relevant web information.
2. A reader agent chooses the best URL and scrapes the page content.
3. A writer chain turns the gathered information into a structured report.
4. A critic chain reviews the report and provides a score and suggestions.
5. The frontend displays the status and final output in a polished dashboard.

This is useful for quick research synthesis, content drafting, fact-gathering, and source-backed topic exploration.

## Features

- Topic-based AI research workflow
- Real-time web search via Tavily
- URL-based content scraping
- Structured report generation
- Automated critique and scoring
- Source extraction from research results
- Streamlit-based UI

## Tech stack

- Python 3.10+
- Streamlit
- LangChain
- LangChain Google GenAI
- Google Gemini API
- Tavily Python SDK
- BeautifulSoup4
- Requests
- python-dotenv

## Project structure

```text
Multi Agent Research Sys/
├── app.py              # Streamlit application UI and orchestration
├── agents.py           # Gemini model setup, agents, prompts, and chains
├── tools.py            # Tavily search tool and URL scraper tool
├── pipeline.py         # Terminal version of the research pipeline
├── requirements.txt    # Python dependencies
├── .env                # Local API keys and config
├── .gitignore          # Git ignore rules
├── README.md           # Project documentation
└── venv/               # Virtual environment (local only)
```

## How it works

### 1. LLM and model setup
The `agents.py` file configures the Gemini model and creates the agent objects using LangChain.

It includes:
- `build_search_agent()`
- `build_reader_agent()`
- `writer_chain`
- `critic_chain`

### 2. Search tool
The `web_search` tool uses Tavily to get recent, relevant results with:
- title
- URL
- snippet content

### 3. Reader tool
The `scrape_url` tool downloads page content and strips out non-essential HTML elements so the model can read the article text more clearly.

### 4. Writer step
The writer prompt asks the model to create a report with:
- Introduction
- Key Findings
- Conclusion
- Sources

### 5. Critic step
The critic prompt evaluates the generated report using a fixed structure:
- Score
- Strengths
- Areas to Improve
- One-line verdict

### 6. UI layer
The `app.py` file renders the dashboard and coordinates the flow for the user interaction.

## Environment variables

Create a `.env` file in the project root with your API keys:

```env
TAVILY_API_KEY=your_tavily_key
GEMINI_API_KEY=your_google_gemini_key
GOOGLE_MODEL=gemini-3.5-flash-lite
```

Notes:
- The app accepts either `GOOGLE_API_KEY` or `GEMINI_API_KEY`.
- `GOOGLE_MODEL` or `GEMINI_MODEL` can be used to override the default Gemini model.
- Gemini model names change over time, so a model may need updating if Google retires it.

## Installation

1. Open the project folder.
2. Create a virtual environment:

```bash
python -m venv venv
```

3. Activate it:

On Windows:

```bash
venv\Scripts\activate
```

On macOS/Linux:

```bash
source venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the app

Start the Streamlit app:

```bash
streamlit run app.py
```

Then open the URL shown in the terminal, typically:

```text
http://localhost:8501
```

## Run the pipeline directly

The project also includes a command-line pipeline in `pipeline.py`:

```bash
python pipeline.py
```

This version prompts for a research topic and runs the workflow in the terminal.

## Dependencies

Key packages are listed in `requirements.txt`, including:
- `langchain`
- `langchain-google-genai`
- `tavily-python`
- `beautifulsoup4`
- `requests`
- `python-dotenv`
- `streamlit`

## Notes

- This project depends on live external APIs.
- A valid Tavily key and Gemini API key are required for full functionality.
- Model availability can change on the Google side, so you may need to revise the model name periodically.
- The project is intended for research assistance and should be checked for factual reliability before using the output as final authority.

## Example use cases

- Researching a topic quickly
- Summarizing recent developments in a field
- Preparing a report with linked sources
- Building a simple AI research workflow with agent tools

## Summary

This project is a practical multi-agent research assistant that automates the steps of searching, reading, synthesizing, and critiquing information using AI. It is a strong example of combining LLM reasoning, external tools, and a modern UI into a usable research app.
