import os
import asyncio
from typing import TypedDict, Annotated
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

load_dotenv("/Users/hemanthpai/Developer/job-search-agent/backend/.env")

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    google_api_key=os.getenv("GEMINI_API_KEY"),
)

# ── 1. The Shared State ──────────────────────────────────────────────────────
class AgentState(TypedDict):
    query: str
    candidate_profile: str
    jobs: list[dict]
    avg_score: float
    attempts: int
    reflection_notes: str

# ── Mock Database of Jobs ────────────────────────────────────────────────────
JOB_DATABASE = [
    # Narrow/Rare jobs
    {"title": "Junior IT Helpdesk", "company": "LocalCorp", "desc": "Reset passwords, printer setups"},
    {"title": "FinOps Chief Officer", "company": "RareFin", "desc": "Executive level only, 15+ years C-suite CFO background"},
    # Broader Cloud jobs
    {"title": "Lead Cloud Infrastructure Architect", "company": "ScaleCloud", "desc": "AWS, Terraform, EKS, Cloud cost reduction strategies"},
    {"title": "Senior DevOps / Platform Engineer", "company": "FintechHQ", "desc": "Manage multi-account AWS infra with Terraform and Kubernetes"},
    {"title": "Staff Solutions Architect", "company": "Enterprise Tech", "desc": "Enterprise cloud migrations, AWS cost optimization, architecture blueprints"},
]

# ── 2. Node 1: Search Node ──────────────────────────────────────────────────
async def search_node(state: AgentState) -> dict:
    attempt = state.get("attempts", 0) + 1
    query = state["query"].lower()
    print(f"\n[Attempt {attempt}] 🔍 Search Node executing query: \"{state['query']}\"")
    
    # Simple simulated retrieval based on keyword overlap
    words = query.split()
    matched_jobs = []
    for job in JOB_DATABASE:
        text = f"{job['title']} {job['desc']}".lower()
        if any(w in text for w in words if len(w) > 3):
            matched_jobs.append(job)
            
    if not matched_jobs:
        matched_jobs = [JOB_DATABASE[0]]  # Fallback to random job if nothing matches
        
    print(f"   Found {len(matched_jobs)} job(s)")
    return {"jobs": matched_jobs, "attempts": attempt}

# ── 3. Node 2: Evaluate Node (LLM Scorer) ────────────────────────────────────
class BatchScoring(BaseModel):
    scores: list[int] = Field(description="List of 0-100 scores for each job in order")
    average_score: float = Field(description="Average score across all jobs")

async def evaluate_node(state: AgentState) -> dict:
    jobs = state["jobs"]
    print(f"🧠 Evaluate Node: Scoring {len(jobs)} jobs against candidate profile...")
    
    summaries = "\n".join([f"{i+1}. {j['title']} @ {j['company']}: {j['desc']}" for i, j in enumerate(jobs)])
    
    evaluator_llm = llm.with_structured_output(BatchScoring)
    prompt = [
        SystemMessage(content="Score each job 0-100 based on fit with the candidate profile. Calculate the average score."),
        HumanMessage(content=f"Candidate:\n{state['candidate_profile']}\n\nJobs:\n{summaries}"),
    ]
    
    result: BatchScoring = await evaluator_llm.ainvoke(prompt)
    print(f"   Scores: {result.scores} -> Average Match: {result.average_score:.1f}%")
    
    return {"avg_score": result.average_score}

# ── 4. Node 3: Refine Node (Reflection & Self-Correction) ─────────────────────
class QueryRefinement(BaseModel):
    why_failed: str = Field(description="1-sentence diagnosis of why the previous query had low scores")
    new_query: str = Field(description="Improved, broader search query (2-4 words)")

async def refine_node(state: AgentState) -> dict:
    print(f"💡 Refine Node: Match quality was too low ({state['avg_score']:.1f}%). Reflecting on query...")
    
    refine_llm = llm.with_structured_output(QueryRefinement)
    prompt = [
        SystemMessage(content="You are an expert recruitment researcher. Diagnose why a search query yielded poor matches and suggest a better search query."),
        HumanMessage(content=f"""
Candidate Profile:
{state['candidate_profile']}

Previous Query that failed: "{state['query']}"
Average match score achieved: {state['avg_score']}%

Suggest a better search query that will find relevant technical roles for this candidate.
"""),
    ]
    
    result: QueryRefinement = await refine_llm.ainvoke(prompt)
    print(f"   Diagnosis: {result.why_failed}")
    print(f"   New Query: \"{result.new_query}\"")
    
    return {
        "query": result.new_query,
        "reflection_notes": result.why_failed,
    }

# ── 5. Conditional Routing Logic (The Edge) ──────────────────────────────────
def routing_decision(state: AgentState) -> str:
    """Decide whether to loop back to search or exit."""
    if state["avg_score"] >= 60:
        print("\n🎉 Quality threshold met (>= 60%). Completing workflow!")
        return "end"
    elif state["attempts"] >= 2:
        print("\n⚠️ Maximum retry attempts reached. Exiting with current best results.")
        return "end"
    else:
        print("\n🔁 Quality below threshold. Routing to Refine Query Node...")
        return "refine"

# ── 6. Assemble the Graph ────────────────────────────────────────────────────
def build_agent():
    workflow = StateGraph(AgentState)
    
    workflow.add_node("search", search_node)
    workflow.add_node("evaluate", evaluate_node)
    workflow.add_node("refine", refine_node)
    
    workflow.set_entry_point("search")
    workflow.add_edge("search", "evaluate")
    
    # Conditional edge: evaluate -> [refine OR END]
    workflow.add_conditional_edges(
        "evaluate",
        routing_decision,
        {
            "refine": "refine",
            "end": END,
        }
    )
    
    # Loop back from refine -> search!
    workflow.add_edge("refine", "search")
    
    return workflow.compile()

# ── Run Experiment 2 ─────────────────────────────────────────────────────────
async def main():
    agent = build_agent()
    
    initial_state: AgentState = {
        "query": "FinOps Chief Officer $300k",  # Intentionally poor initial query
        "candidate_profile": """
Senior Cloud Architect with 8 years experience.
Specializes in AWS (Solutions Architect Professional certified), Terraform, EKS.
Strong track record reducing enterprise cloud bills through FinOps and architecture redesign.
Looking for Senior / Lead / Principal Architect or DevOps leadership roles.
""",
        "jobs": [],
        "avg_score": 0.0,
        "attempts": 0,
        "reflection_notes": "",
    }
    
    print("="*65)
    print("EXPERIMENT 2: LangGraph Self-Correction & Reflection Loop")
    print("="*65)
    final_state = await agent.ainvoke(initial_state)
    
    print("\n" + "="*65)
    print("FINAL SUMMARY:")
    print(f"Final Query Used: \"{final_state['query']}\"")
    print(f"Total Attempts:   {final_state['attempts']}")
    print(f"Final Avg Score:  {final_state['avg_score']:.1f}%")
    print("="*65)

if __name__ == "__main__":
    asyncio.run(main())
