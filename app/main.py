"""FastAPI application for a bilingual editorial portfolio site."""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.content import (
    DEFAULT_LANG,
    ROOT_DIR,
    SUPPORTED_LANGS,
    get_all_project_slugs,
    get_project_with_neighbors,
    load_content,
)

STATIC_DIR = ROOT_DIR / "public" / "static"
TEMPLATES_DIR = ROOT_DIR / "templates"

app = FastAPI(
    title="Editorial Portfolio",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def _base_url(request: Request) -> str:
    return str(request.base_url).rstrip("/")


def _common_context(
    request: Request,
    lang: str,
    *,
    page_path: str = "",
    page_title: str | None = None,
    page_description: str | None = None,
    is_home: bool = True,
) -> dict:
    content = load_content(lang)
    other_lang = content["other_lang"]
    base = _base_url(request)

    canonical_suffix = f"/{lang}{page_path}"
    alt_suffix = f"/{other_lang}{page_path}"

    return {
        "request": request,
        "content": content,
        "lang": lang,
        "is_home": is_home,
        "page_title": page_title or content["site"]["title"],
        "page_description": page_description or content["site"]["description"],
        "canonical_url": f"{base}{canonical_suffix}",
        "switch_lang_url": alt_suffix,
        "zh_url": f"{base}/zh{page_path}",
        "en_url": f"{base}/en{page_path}",
    }


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse(url=f"/{DEFAULT_LANG}", status_code=307)


@app.get("/favicon.ico", include_in_schema=False)
async def favicon() -> RedirectResponse:
    return RedirectResponse(url="/static/images/favicon.svg", status_code=301)


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/robots.txt", response_class=PlainTextResponse)
async def robots_txt(request: Request) -> str:
    base = _base_url(request)
    return f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n"


@app.get("/sitemap.xml")
async def sitemap_xml(request: Request) -> Response:
    base = _base_url(request)
    urls: list[str] = []

    for lang in SUPPORTED_LANGS:
        urls.append(f"{base}/{lang}")
        for slug in get_all_project_slugs(lang):
            urls.append(f"{base}/{lang}/projects/{escape(slug)}")

    items = "".join(
        f"<url><loc>{escape(url)}</loc></url>" for url in urls
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"{items}"
        "</urlset>"
    )
    return Response(content=xml, media_type="application/xml")


@app.get("/{lang}", response_class=HTMLResponse)
@app.get("/{lang}/", response_class=HTMLResponse)
async def home(request: Request, lang: str) -> HTMLResponse:
    if lang not in SUPPORTED_LANGS:
        raise HTTPException(status_code=404, detail="Page not found")

    context = _common_context(request, lang, page_path="", is_home=True)
    return templates.TemplateResponse(request=request, name="home.html", context=context)


@app.get("/{lang}/projects/{slug}", response_class=HTMLResponse)
async def project_detail(request: Request, lang: str, slug: str) -> HTMLResponse:
    if lang not in SUPPORTED_LANGS:
        raise HTTPException(status_code=404, detail="Page not found")

    project, prev_project, next_project = get_project_with_neighbors(lang, slug)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    content = load_content(lang)
    page_title = f"{project['title']} — {content['site']['name']}"
    context = _common_context(
        request,
        lang,
        page_path=f"/projects/{slug}",
        page_title=page_title,
        page_description=project["summary"],
        is_home=False,
    )
    context.update(
        {
            "project": project,
            "prev_project": prev_project,
            "next_project": next_project,
        }
    )
    return templates.TemplateResponse(request=request, name="project.html", context=context)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> Response:
    if exc.status_code == 404:
        path = request.url.path
        lang = "en" if path == "/en" or path.startswith("/en/") else DEFAULT_LANG
        context = _common_context(request, lang, page_path="", is_home=False)
        context["page_title"] = f"404 — {context['content']['site']['name']}"
        return templates.TemplateResponse(
            request=request,
            name="404.html",
            context=context,
            status_code=404,
        )

    return PlainTextResponse(str(exc.detail), status_code=exc.status_code)
