import os
import asyncio
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

load_dotenv("/Users/hemanthpai/Developer/job-search-agent/backend/.env")

# Tricky evaluation scenario: High seniority, wrong tech stack
CANDIDATE = """
Senior Backend Infrastructure Engineer with 7 years of experience.
Expert in Go (Golang), Kubernetes, Docker, gRPC, and PostgreSQL.
Led migrations of monolithic systems into microservices handling 50k req/sec.
No experience with Python or dynamic scripting languages.
"""

JOB = """
Job Title: Senior Python / Django Developer
Company: DataFin Tech
Requirements:
- 5+ years of production Python and Django experience.
- Deep understanding of Python internals, async/await, and Celery.
- Relational databases (PostgreSQL) and REST APIs.
- Experience building scalable backend microservices.
"""

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    google_api_key=os.getenv("GEMINI_API_KEY"),
)

# ── Method 1: The Naive Prompt (Guessing first) ──────────────────────────────
async def run_naive_method():
    print("\n" + "="*60)
    print("METHOD 1: Naive Direct Prompting (No structured reasoning)")
    print("="*60)
    prompt = [
        SystemMessage(content="You are a hiring recruiter. Rate candidate fit from 0 to 100. Output ONLY the number."),
        HumanMessage(content=f"Candidate:\n{CANDIDATE}\n\nJob:\n{JOB}"),
    ]
    response = await llm.ainvoke(prompt)
    content = response.content
    if isinstance(content, list):
        content = "".join([c.get("text", str(c)) if isinstance(c, dict) else str(c) for c in content])
    print(f"Raw Output from LLM: {str(content).strip()}")


# ── Method 2: Chain-of-Thought + Pydantic Structured Output ──────────────────
class JobEvaluation(BaseModel):
    matching_skills: list[str] = Field(description="Skills that match the requirements")
    critical_missing_skills: list[str] = Field(description="Crucial skills the candidate lacks")
    seniority_match: bool = Field(description="Does the candidate meet the seniority level?")
    reasoning: str = Field(description="2-sentence objective justification")
    calibrated_score: int = Field(description="Final score 0-100 considering critical missing skills")


async def run_structured_method():
    print("\n" + "="*60)
    print("METHOD 2: Structured Output & Chain-of-Thought (Reasoning before Score)")
    print("="*60)
    
    # We use LangChain's .with_structured_output to force Gemini into strict JSON Schema
    structured_llm = llm.with_structured_output(JobEvaluation)
    
    prompt = [
        SystemMessage(content="""You are an expert technical hiring bar-raiser.
Carefully evaluate candidate fit against job requirements.
Identify missing core requirements before deciding the final score."""),
        HumanMessage(content=f"Candidate:\n{CANDIDATE}\n\nJob:\n{JOB}"),
    ]
    
    result: JobEvaluation = await structured_llm.ainvoke(prompt)
    
    print(f"✅ Matching Skills:          {result.matching_skills}")
    print(f"❌ Critical Missing Skills:   {result.critical_missing_skills}")
    print(f"👔 Seniority Match:          {result.seniority_match}")
    print(f"🧠 Reasoning:                {result.reasoning}")
    print(f"🎯 Calibrated Score:         {result.calibrated_score}/100")


async def main():
    await run_naive_method()
    await run_structured_method()

if __name__ == "__main__":
    asyncio.run(main())
