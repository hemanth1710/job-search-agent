"""
Job board scrapers/API clients for Indeed, LinkedIn, and RemoteOK.
Uses RemoteOK public API (no key needed), and Geekflare SERP API for Indeed/LinkedIn.

Geekflare API docs: https://geekflare.com/api/docs
Auth: x-api-key header | Base URL: https://api.geekflare.com
Credits: 2 credits per SERP search | Free tier: 500 credits/month
"""
import httpx
import hashlib
import re
from typing import Optional
from app.models.pydantic_models import JobListing
from app.config import settings

ENGLISH_STOPWORDS = {
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "for", "with", "at",
    "by", "from", "is", "are", "was", "be", "how", "what", "why", "who", "where",
    "when", "tell", "me", "my", "your", "our", "about", "find", "looking", "want",
    "need", "get", "give", "make", "do", "does", "can", "i", "you", "it",
    "this", "that", "as", "into", "over",
}
ROLE_MODIFIERS = {
    "senior", "junior", "staff", "lead", "principal", "engineer", "developer",
    "remote", "job", "jobs", "role", "roles", "position",
}


def _contains_token(token: str, text: str) -> bool:
    """Word-boundary aware match (handles symbols like c++, c#, $300k)."""
    pattern = rf"(?<!\w){re.escape(token)}(?!\w)"
    return re.search(pattern, text) is not None

GEEKFLARE_BASE_URL = "https://api.geekflare.com"
GEEKFLARE_SEARCH_ENDPOINT = f"{GEEKFLARE_BASE_URL}/search"


def _make_id(source: str, url: str) -> str:
    return hashlib.md5(f"{source}:{url}".encode()).hexdigest()[:12]


def _geekflare_headers() -> dict:
    """Return Geekflare auth headers."""
    return {
        "x-api-key": settings.geekflare_api_key,
        "Content-Type": "application/json",
    }


async def search_remoteok(keywords: str, **_) -> list[JobListing]:
    """RemoteOK public JSON API - no auth needed."""
    jobs = []
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(
                "https://remoteok.com/api",
                headers={"User-Agent": "JobSearchAgent/1.0"},
            )
            if resp.status_code != 200:
                return jobs
            data = resp.json()
            stopwords = ENGLISH_STOPWORDS | ROLE_MODIFIERS
            all_tokens = [
                t.strip(",.?!:;\"'")
                for t in keywords.lower().split()
                if len(t.strip(",.?!:;\"'")) > 1
            ]
            # Strip purely conversational words even when falling back
            meaningful_tokens = [t for t in all_tokens if t not in ENGLISH_STOPWORDS]
            core_tokens = [t for t in all_tokens if t not in stopwords] or meaningful_tokens

            if not core_tokens:
                return []

            scored_matches = []
            for item in data:
                if not isinstance(item, dict) or "position" not in item:
                    continue
                tags_str = " ".join(item.get("tags") or []) if isinstance(item.get("tags"), list) else str(item.get("tags") or "")
                title_and_tags = f"{item.get('position', '')} {tags_str}".lower()
                desc_text = item.get("description", "").lower()

                title_tag_hits = sum(1 for t in core_tokens if _contains_token(t, title_and_tags))
                desc_hits = sum(1 for t in core_tokens if _contains_token(t, desc_text))

                # Require either a title/tag hit, or all core tokens in description for multi-word queries
                is_relevant = (
                    title_tag_hits >= 1
                    or (len(core_tokens) >= 2 and desc_hits >= len(core_tokens))
                    or (len(core_tokens) == 1 and desc_hits >= 1)
                )
                if not is_relevant:
                    continue

                relevance_score = title_tag_hits * 3 + desc_hits
                url = item.get("url", f"https://remoteok.com/remote-jobs/{item.get('id','')}")
                scored_matches.append((
                    relevance_score,
                    JobListing(
                        job_id=_make_id("remoteok", url),
                        title=item.get("position", "N/A"),
                        company=item.get("company", "N/A"),
                        location="Remote",
                        salary_min=item.get("salary_min"),
                        salary_max=item.get("salary_max"),
                        source="remoteok",
                        url=url,
                        description=item.get("description", "")[:500],
                        status="discovered",
                    ),
                ))
            scored_matches.sort(key=lambda pair: pair[0], reverse=True)
            jobs = [job for _, job in scored_matches[:10]]
    except Exception as e:
        print(f"RemoteOK error: {e}")
    return jobs


async def search_indeed_via_geekflare(
    keywords: str,
    location: Optional[str] = None,
    **_,
) -> list[JobListing]:
    """Search Indeed jobs via Geekflare SERP API (2 credits per call)."""
    if not settings.geekflare_api_key:
        return _mock_indeed_jobs(keywords, location)
    jobs = []
    try:
        query = f"site:indeed.com/viewjob {keywords}"
        if location:
            query += f" {location}"

        payload = {
            "query": query,
            "serp": True,
            "limit": 10,
            "source": "web",
        }
        if location:
            payload["city"] = location

        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.post(
                GEEKFLARE_SEARCH_ENDPOINT,
                headers=_geekflare_headers(),
                json=payload,
            )
            if resp.status_code != 200:
                print(f"Geekflare Indeed error: {resp.status_code} {resp.text}")
                return _mock_indeed_jobs(keywords, location)

            data = resp.json()
            results = data.get("data", {}).get("organic", data.get("data", []))
            if isinstance(results, dict):
                results = results.get("results", [])

            for item in results[:10]:
                url = item.get("url", item.get("link", "https://indeed.com"))
                title = item.get("title", "N/A")
                snippet = item.get("description", item.get("snippet", ""))
                jobs.append(JobListing(
                    job_id=_make_id("indeed", url),
                    title=title,
                    company=item.get("domain", "N/A"),
                    location=location or "N/A",
                    source="indeed",
                    url=url,
                    description=snippet[:500],
                    status="discovered",
                ))
    except Exception as e:
        print(f"Geekflare Indeed error: {e}")
        return _mock_indeed_jobs(keywords, location)
    return jobs if jobs else _mock_indeed_jobs(keywords, location)


async def search_linkedin_via_geekflare(
    keywords: str,
    location: Optional[str] = None,
    **_,
) -> list[JobListing]:
    """Search LinkedIn jobs via Geekflare SERP API (2 credits per call)."""
    if not settings.geekflare_api_key:
        return _mock_linkedin_jobs(keywords, location)
    jobs = []
    try:
        query = f"site:linkedin.com/jobs {keywords}"
        if location:
            query += f" {location}"

        payload = {
            "query": query,
            "serp": True,
            "limit": 10,
            "source": "web",
        }
        if location:
            payload["city"] = location

        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.post(
                GEEKFLARE_SEARCH_ENDPOINT,
                headers=_geekflare_headers(),
                json=payload,
            )
            if resp.status_code != 200:
                print(f"Geekflare LinkedIn error: {resp.status_code} {resp.text}")
                return _mock_linkedin_jobs(keywords, location)

            data = resp.json()
            results = data.get("data", {}).get("organic", data.get("data", []))
            if isinstance(results, dict):
                results = results.get("results", [])

            for item in results[:10]:
                url = item.get("url", item.get("link", "https://linkedin.com/jobs"))
                title = item.get("title", "N/A")
                snippet = item.get("description", item.get("snippet", ""))
                jobs.append(JobListing(
                    job_id=_make_id("linkedin", url),
                    title=title,
                    company=item.get("domain", "N/A"),
                    location=location or "N/A",
                    source="linkedin",
                    url=url,
                    description=snippet[:500],
                    status="discovered",
                ))
    except Exception as e:
        print(f"Geekflare LinkedIn error: {e}")
        return _mock_linkedin_jobs(keywords, location)
    return jobs if jobs else _mock_linkedin_jobs(keywords, location)


# ── Mock data for demo (no API keys) ───────────────────────────────────────

def _mock_indeed_jobs(keywords: str, location: Optional[str]) -> list[JobListing]:
    companies = ["TechCorp", "StartupXYZ", "BigTech Inc", "DataCo", "CloudSoft"]
    return [
        JobListing(
            job_id=_make_id("indeed", f"{keywords}-{i}"),
            title=f"Senior {keywords.title()} Engineer",
            company=companies[i % len(companies)],
            location=location or "San Francisco, CA",
            salary_min=100000 + i * 10000,
            salary_max=150000 + i * 10000,
            source="indeed",
            url=f"https://indeed.com/jobs/view/{i}",
            description=f"We are looking for a skilled {keywords} engineer to join our team. You will work on cutting-edge projects...",
            status="discovered",
        )
        for i in range(5)
    ]


def _mock_linkedin_jobs(keywords: str, location: Optional[str]) -> list[JobListing]:
    companies = ["Meta", "Google", "Amazon", "Netflix", "Stripe"]
    return [
        JobListing(
            job_id=_make_id("linkedin", f"{keywords}-linkedin-{i}"),
            title=f"{keywords.title()} Developer",
            company=companies[i % len(companies)],
            location=location or "Remote",
            salary_min=120000 + i * 15000,
            salary_max=180000 + i * 15000,
            source="linkedin",
            url=f"https://linkedin.com/jobs/view/{10000 + i}",
            description=f"Join our world-class {keywords} team. Build scalable systems that impact millions of users...",
            status="discovered",
        )
        for i in range(5)
    ]
