from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.routes.deps import get_current_user
from app.repo.db import get_db
from app.repo.user_repo import reset_account
from app.services.market_service import MarketDataService
from app.services.portfolio_service import PortfolioService

templates = Jinja2Templates(directory="app/templates")

router = APIRouter()

market_service = MarketDataService()
portfolio_service = PortfolioService()


@router.get("/portfolio", response_class=HTMLResponse)
def portfolio(
    request: Request,
    user=Depends(get_current_user),
    conn=Depends(get_db),
):
    quotes = market_service.get_quotes()
    prices = {sym: q.price for sym, q in quotes.items()}
    data = portfolio_service.get_portfolio(conn, user.id, prices)
    use_mock = any(q.source == "mock" for q in quotes.values())
    return templates.TemplateResponse(
        "portfolio/portfolio.html",
        {
            "request": request,
            "user": user,
            "portfolio": data,
            "use_mock": use_mock,
        },
    )


@router.post("/settings/reset", response_class=HTMLResponse)
def reset_paper_account(
    request: Request,
    user=Depends(get_current_user),
    conn=Depends(get_db),
):
    reset_account(conn, user.id)
    return RedirectResponse(url="/portfolio", status_code=303)

