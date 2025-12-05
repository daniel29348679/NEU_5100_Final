from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.providers.quotes import SUPPORTED_SYMBOLS
from app.routes.deps import get_current_user
from app.services.market_service import MarketDataService

templates = Jinja2Templates(directory="app/templates")

router = APIRouter()

market_service = MarketDataService()


@router.get("/markets", response_class=HTMLResponse)
def markets(request: Request, user=Depends(get_current_user)):
    quotes = market_service.get_quotes()
    use_mock = any(q.source == "mock" for q in quotes.values())
    return templates.TemplateResponse(
        "markets/dashboard.html",
        {
            "request": request,
            "user": user,
            "quotes": quotes,
            "symbols": SUPPORTED_SYMBOLS,
            "use_mock": use_mock,
        },
    )


@router.get("/markets/rows", response_class=HTMLResponse)
def markets_rows(request: Request, user=Depends(get_current_user)):
    quotes = market_service.get_quotes()
    use_mock = any(q.source == "mock" for q in quotes.values())
    return templates.TemplateResponse(
        "markets/_rows.html",
        {
            "request": request,
            "quotes": quotes,
            "symbols": SUPPORTED_SYMBOLS,
            "use_mock": use_mock,
        },
    )
