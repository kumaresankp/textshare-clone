import random
import string
from pathlib import Path

from sqlalchemy import select

from pygments import highlight
from pygments.lexers import get_lexer_by_name
from pygments.formatters import HtmlFormatter

from starlette.requests import Request
from starlette.responses import RedirectResponse
from starlette.templating import Jinja2Templates

from app.database import SessionLocal
from app.models import Paste

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def generate_slug(length=6):
    return ''.join(
        random.choices(
            string.ascii_letters + string.digits,
            k=length
        )
    )


async def homepage(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
    )


async def create_paste(request: Request):
    form = await request.form()

    title = form.get("title")
    content = form.get("content")
    language = form.get("language")

    slug = generate_slug()

    async with SessionLocal() as session:
        paste = Paste(
            slug=slug,
            title=title,
            content=content,
            language=language
        )

        session.add(paste)

        await session.commit()

    return RedirectResponse(
        url=f"/paste/{slug}",
        status_code=302
    )


async def view_paste(request: Request):
    slug = request.path_params["slug"]

    async with SessionLocal() as session:
        result = await session.execute(
            select(Paste).where(Paste.slug == slug)
        )

        paste = result.scalar_one_or_none()

    if not paste:
        return templates.TemplateResponse(
            request,
            "paste.html",
            {
                "error": "Paste not found"
            }
        )

    lexer = get_lexer_by_name(
        paste.language,
        stripall=True
    )

    formatter = HtmlFormatter(
        linenos=True,
        cssclass="code",
        style="monokai"
    )

    highlighted_code = highlight(
        paste.content,
        lexer,
        formatter
    )

    return templates.TemplateResponse(
        request,
        "paste.html",
        {
            "paste": paste,
            "code": highlighted_code,
            "style": formatter.get_style_defs('.code')
        }
    )