from pathlib import Path
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url
from dotenv import load_dotenv
import os

load_dotenv(dotenv_path=Path(__file__).resolve().parent / ".env")

# model setup: support either naming convention used across projects
api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("No Gemini API key found in GOOGLE_API_KEY or GEMINI_API_KEY environment variable!")

# Prefer a currently supported Gemini model. Override with GOOGLE_MODEL or GEMINI_MODEL if needed.
# NOTE (Aug 2026): the 2.x Flash line (gemini-2.5-flash, gemini-2.0-flash, etc.)
# has been retired/deprecated for new users. Current GA models are the 3.x
# line — gemini-3.5-flash-lite is the cheapest/highest-throughput option
# (best for staying under free-tier limits), gemini-3.6-flash trades a bit
# more quota for stronger reasoning. Model availability shifts fast, so if
# this ever 404s again, check https://ai.google.dev/gemini-api/docs/models
model_name = os.getenv("GOOGLE_MODEL") or os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"
llm = ChatGoogleGenerativeAI(
    model=model_name,
    temperature=0,
    google_api_key=api_key,
)


#1st agent 
def build_search_agent():
    return create_agent(
        model = llm,
        tools= [web_search]
    )

#2nd agent 

def build_reader_agent():
    return create_agent(
        model = llm,
        tools = [scrape_url]
    )


#writer chain 

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed research report on the topic below.

Topic: {topic}

Research Gathered:
{research}

Structure the report as:
- Introduction
- Key Findings (minimum 3 well-explained points)
- Conclusion
- Sources (list all URLs found in the research)

Be detailed, factual and professional."""),
])

writer_chain = writer_prompt | llm | StrOutputParser()

#critic_chain 

critic_prompt = ChatPromptTemplate.from_messages([
     ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.

Report:
{report}

Respond in this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""),
])

critic_chain = critic_prompt | llm | StrOutputParser()