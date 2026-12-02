from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import Optional

from app.models.database import get_db
from app.models.schemas import JobApplication
from app.models.pydantic_models import (
    JobListing,
    SearchRequest,
    ApplicationRequest,
    ApplicationStatusUpdate,
    SearchResponse,
)
from app.agents.job_search_graph import job_graph
from app.agents.application_agent import generate_cover_letter
from app.config import settings
from app.services.llm_factory import get_gateway_admin_base_url
import httpx

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.post("/search", response_model=SearchResponse)
async def search_jobs(
    req: SearchRequest,
    db: AsyncSession = Depends(get_db),
):
    """Run the LangGraph job search pipeline with structured evals & reflection loop."""
    result = await job_graph.ainvoke({
        "search_request": req,
        "current_query": req.keywords,
        "raw_jobs": [],
        "ranked_jobs": [],
        "avg_score": 0.0,
        "attempts": 0,
        "refined_query": None,
        "reflection_notes": None,
        "rejected": False,
        "rejection_reason": None,
        "status": "starting",
        "error": None,
    })

    if result.get("rejected"):
        return SearchResponse(
            jobs=[],
            total=0,
            status="rejected",
            attempts=0,
            rejected=True,
            rejection_reason=result.get("rejection_reason"),
        )

    jobs = result.get("ranked_jobs", [])

    # Persist discovered listings to database
    for job in jobs:
        existing = await db.execute(
            select(JobApplication).where(JobApplication.job_id == job.job_id)
        )
        if not existing.scalar_one_or_none():
            db_job = JobApplication(
                job_id=job.job_id,
                title=job.title,
                company=job.company,
                location=job.location,
                salary_min=job.salary_min,
                salary_max=job.salary_max,
                source=job.source,
                url=job.url,
                description=job.description,
                match_score=job.match_score,
                status="discovered",
                notes=job.reasoning,
            )
            db.add(db_job)
    await db.commit()

    return SearchResponse(
        jobs=jobs,
        total=len(jobs),
        status=result.get("status", "completed"),
        attempts=result.get("attempts", 1),
        refined_query=result.get("refined_query"),
        reflection_notes=result.get("reflection_notes"),
    )


@router.get("/applications")
async def get_applications(
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get all tracked job applications."""
    query = select(JobApplication).order_by(JobApplication.created_at.desc())
    if status:
        query = query.where(JobApplication.status == status)
    result = await db.execute(query)
    apps = result.scalars().all()
    return [
        {
            "job_id": a.job_id,
            "title": a.title,
            "company": a.company,
            "location": a.location,
            "salary_min": a.salary_min,
            "salary_max": a.salary_max,
            "source": a.source,
            "url": a.url,
            "description": a.description,
            "match_score": a.match_score,
            "status": a.status,
            "applied_at": a.applied_at.isoformat() if a.applied_at else None,
            "notes": a.notes,
        }
        for a in apps
    ]


@router.post("/apply/{job_id}")
async def apply_to_job(
    job_id: str,
    req: ApplicationRequest,
    db: AsyncSession = Depends(get_db),
):
    """Generate anti-hallucination cover letter with AI and mark job as applied."""
    result = await db.execute(
        select(JobApplication).where(JobApplication.job_id == job_id)
    )
    db_job = result.scalar_one_or_none()
    if not db_job:
        raise HTTPException(status_code=404, detail="Job not found")

    job_listing = JobListing(
        job_id=db_job.job_id,
        title=db_job.title,
        company=db_job.company,
        location=db_job.location,
        source=db_job.source,
        url=db_job.url,
        description=db_job.description,
    )

    cover_letter = await generate_cover_letter(job_listing, req)

    await db.execute(
        update(JobApplication)
        .where(JobApplication.job_id == job_id)
        .values(status="applied", notes=f"Cover letter:\n\n{cover_letter[:800]}")
    )
    await db.commit()

    return {
        "success": True,
        "cover_letter": cover_letter,
        "job_id": job_id,
        "message": f"Applied to {db_job.title} at {db_job.company}",
    }


@router.patch("/applications/{job_id}/status")
async def update_application_status(
    job_id: str,
    update_req: ApplicationStatusUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update the status of a tracked application."""
    valid_statuses = ["discovered", "applied", "interview", "rejected", "offer"]
    if update_req.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")

    result = await db.execute(
        select(JobApplication).where(JobApplication.job_id == job_id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Application not found")

    values = {"status": update_req.status}
    if update_req.notes:
        values["notes"] = update_req.notes

    await db.execute(
        update(JobApplication)
        .where(JobApplication.job_id == job_id)
        .values(**values)
    )
    await db.commit()
    return {"success": True, "job_id": job_id, "new_status": update_req.status}


@router.get("/stats")
async def get_stats(db: AsyncSession = Depends(get_db)):
    """Get application funnel statistics."""
    from sqlalchemy import func
    result = await db.execute(
        select(JobApplication.status, func.count(JobApplication.id))
        .group_by(JobApplication.status)
    )
    rows = result.all()
    stats = {row[0]: row[1] for row in rows}
    return {
        "total": sum(stats.values()),
        "discovered": stats.get("discovered", 0),
        "applied": stats.get("applied", 0),
        "interview": stats.get("interview", 0),
        "rejected": stats.get("rejected", 0),
        "offer": stats.get("offer", 0),
    }


@router.get("/llm-usage")
async def get_llm_usage():
    """Fetch live token, cost, and per-node usage metrics from the LiteLLM Gateway."""
    if not settings.llm_gateway_url:
        return {
            "gateway_enabled": False,
            "message": "LLM Gateway not configured; running direct Gemini calls.",
        }

    admin_base = get_gateway_admin_base_url()
    headers = {"Authorization": f"Bearer {settings.llm_gateway_api_key or 'sk-litellm-master-key-dev'}"}

    logs = []
    try:
        from datetime import datetime, timedelta, timezone
        now = datetime.now(timezone.utc)
        start_date = (now - timedelta(days=30)).strftime("%Y-%m-%d")
        end_date = (now + timedelta(days=1)).strftime("%Y-%m-%d")
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                f"{admin_base}/spend/logs/v2",
                headers=headers,
                params={"start_date": start_date, "end_date": end_date, "page_size": 50},
            )
            if resp.status_code != 200:
                resp = await client.get(f"{admin_base}/spend/logs", headers=headers)
            if resp.status_code == 200:
                payload = resp.json()
                logs = payload.get("data", payload) if isinstance(payload, dict) else payload
    except Exception as e:
        return {
            "gateway_enabled": True,
            "error": str(e),
            "total_requests": 0,
            "total_tokens": 0,
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_spend_usd": 0.0,
            "by_node": {},
            "recent_logs": [],
        }

    if not isinstance(logs, list):
        logs = []

    total_tokens = 0
    prompt_tokens = 0
    completion_tokens = 0
    total_spend = 0.0
    by_node: dict[str, dict] = {}
    recent_logs = []

    for entry in logs:
        if not isinstance(entry, dict):
            continue
        p_tok = int(entry.get("prompt_tokens") or 0)
        c_tok = int(entry.get("completion_tokens") or 0)
        t_tok = int(entry.get("total_tokens") or (p_tok + c_tok))
        spend = float(entry.get("spend") or 0.0)

        prompt_tokens += p_tok
        completion_tokens += c_tok
        total_tokens += t_tok
        total_spend += spend

        meta = entry.get("metadata") or {}
        raw_tags = entry.get("request_tags") or meta.get("tags") or []
        custom_tags = [t for t in raw_tags if isinstance(t, str) and not t.startswith("User-Agent:")]
        node_tag = meta.get("node") or (custom_tags[0] if custom_tags else "unknown")

        bucket = by_node.setdefault(node_tag, {"requests": 0, "tokens": 0, "spend_usd": 0.0})
        bucket["requests"] += 1
        bucket["tokens"] += t_tok
        bucket["spend_usd"] = round(bucket["spend_usd"] + spend, 6)

        if len(recent_logs) < 10:
            recent_logs.append({
                "model": entry.get("model"),
                "node": node_tag,
                "prompt_tokens": p_tok,
                "completion_tokens": c_tok,
                "total_tokens": t_tok,
                "spend_usd": round(spend, 6),
                "status": entry.get("status", "success"),
                "start_time": entry.get("startTime") or entry.get("start_time"),
            })

    return {
        "gateway_enabled": True,
        "gateway_ui_url": "http://localhost:4000/ui",
        "total_requests": len(logs),
        "total_tokens": total_tokens,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_spend_usd": round(total_spend, 6),
        "by_node": by_node,
        "recent_logs": recent_logs,
    }
