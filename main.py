import base64
import os
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]
GITHUB_REPO = "GuillaumeVerb/guillaumeastro-site"

class PushRequest(BaseModel):
    product_slug: str
    html_content: str

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/push-to-github")
async def push_to_github(req: PushRequest):
    path = f"{req.product_slug}/index.html"
    url = f"https://api.github.com/repos/{GITHUB_REPO}/contents/{path}"
    content_b64 = base64.b64encode(req.html_content.encode("utf-8")).decode("ascii")
    
    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28"
    }
    
    async with httpx.AsyncClient() as client:
        check = await client.get(url, headers=headers)
        sha = check.json().get("sha") if check.status_code == 200 else None
        body = {"message": f"feat: landing {req.product_slug}", "content": content_b64}
        if sha:
            body["sha"] = sha
        response = await client.put(url, headers=headers, json=body)
    
    if response.status_code not in (200, 201):
        raise HTTPException(status_code=response.status_code, detail=response.json())
    
    return {
        "github_url": f"https://github.com/{GITHUB_REPO}/blob/main/{path}",
        "deployment_url": f"https://guillaumeastro.com/{req.product_slug}"
    }
