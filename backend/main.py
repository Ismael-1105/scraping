from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from scraper import analyze_job_fit, extract_job_offers, scrape_linkedin_profile_preferences, scrape_static, scrape_dynamic
import csv, json, io

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScrapeRequest(BaseModel):
    url: str
    mode: str = "static"  # "static" | "dynamic"
    target_role: str = ""
    include_terms: list[str] = Field(default_factory=list)
    exclude_terms: list[str] = Field(default_factory=list)
    remote_preference: str = "any"  # "any" | "remote" | "onsite"
@app.post("/scrape")
def scrape(req: ScrapeRequest):
    try:
        profile = scrape_linkedin_profile_preferences()

        if req.mode == "dynamic":
            data, html = scrape_dynamic(req.url)
        else:
            data, html = scrape_static(req.url)
        analysis = analyze_job_fit(
            data,
            target_role=req.target_role,
            include_terms=req.include_terms,
            exclude_terms=req.exclude_terms,
            remote_preference=req.remote_preference,
            profile=profile,
        )
        offers = extract_job_offers(
            html,
            req.url,
            target_role=req.target_role,
            include_terms=req.include_terms,
            exclude_terms=req.exclude_terms,
            remote_preference=req.remote_preference,
            profile=profile,
        )
        return {"success": True, "data": data, "analysis": analysis, "offers": offers, "profile": profile}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/export/csv")
def export_csv(req: ScrapeRequest):
    try:
        data, _ = scrape_static(req.url) if req.mode == "static" else scrape_dynamic(req.url)
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["type", "content"])
        writer.writerow(["title", data["title"]])
        for h in data["headings"]:
            writer.writerow(["heading", h])
        for p in data["paragraphs"]:
            writer.writerow(["paragraph", p])
        for l in data["links"]:
            writer.writerow(["link", f'{l["text"]} | {l["href"]}'])
        output.seek(0)
        return StreamingResponse(output, media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=scrape.csv"})
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/export/json")
def export_json(req: ScrapeRequest):
    try:
        data, _ = scrape_static(req.url) if req.mode == "static" else scrape_dynamic(req.url)
        output = io.StringIO(json.dumps(data, ensure_ascii=False, indent=2))
        return StreamingResponse(output, media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=scrape.json"})
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))