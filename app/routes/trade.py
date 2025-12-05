from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.routes.deps import get_current_user
from app.repo.db import get_db
from app.repo.trading_repo import get_price_samples_24h, list_trades
from app.services.market_service import MarketDataService
from app.services.trade_service import TradeService

templates = Jinja2Templates(directory="app/templates")

router = APIRouter()

market_service = MarketDataService()
trade_service = TradeService()


@router.get("/symbol/{symbol}", response_class=HTMLResponse)
def symbol_detail(
    symbol: str,
    request: Request,
    user=Depends(get_current_user),
    conn=Depends(get_db),
):
    quotes = market_service.get_quotes()
    quote = quotes.get(symbol.upper())
    samples = get_price_samples_24h(conn, symbol.upper())
    return templates.TemplateResponse(
        "markets/symbol_detail.html",
        {
            "request": request,
            "user": user,
            "symbol": symbol.upper(),
            "quote": quote,
            "samples": samples,
            "use_mock": quote.source == "mock" if quote else False,
            "error": None,
            "success": None,
        },
    )


@router.post("/symbol/{symbol}/buy", response_class=HTMLResponse)
def market_buy(
    symbol: str,
    request: Request,
    quote_amount: float = Form(...),
    user=Depends(get_current_user),
    conn=Depends(get_db),
):
    quotes = market_service.get_quotes()
    quote = quotes.get(symbol.upper())
    if not quote:
        return RedirectResponse(url=f"/symbol/{symbol}", status_code=303)
    try:
        trade, pnl = trade_service.execute_market_buy(conn, user.id, symbol.upper(), quote_amount, quote.price)
        success = f"Bought {trade.base_qty:.6f} {symbol.upper()} at {quote.price:.2f} USDT"
        error = None
    except ValueError as exc:
        success = None
        error = str(exc)
    samples = get_price_samples_24h(conn, symbol.upper())
    return templates.TemplateResponse(
        "markets/symbol_detail.html",
        {
            "request": request,
            "user": user,
            "symbol": symbol.upper(),
            "quote": quote,
            "samples": samples,
            "use_mock": quote.source == "mock",
            "error": error,
            "success": success,
        },
    )


@router.post("/symbol/{symbol}/sell", response_class=HTMLResponse)
def market_sell(
    symbol: str,
    request: Request,
    base_qty: float = Form(...),
    user=Depends(get_current_user),
    conn=Depends(get_db),
):
    quotes = market_service.get_quotes()
    quote = quotes.get(symbol.upper())
    if not quote:
        return RedirectResponse(url=f"/symbol/{symbol}", status_code=303)
    try:
        trade, pnl = trade_service.execute_market_sell(conn, user.id, symbol.upper(), base_qty, quote.price)
        success = f"Sold {trade.base_qty:.6f} {symbol.upper()} at {quote.price:.2f} USDT"
        error = None
    except ValueError as exc:
        success = None
        error = str(exc)
    samples = get_price_samples_24h(conn, symbol.upper())
    return templates.TemplateResponse(
        "markets/symbol_detail.html",
        {
            "request": request,
            "user": user,
            "symbol": symbol.upper(),
            "quote": quote,
            "samples": samples,
            "use_mock": quote.source == "mock",
            "error": error,
            "success": success,
        },
    )


@router.get("/history", response_class=HTMLResponse)
def history(
    request: Request,
    user=Depends(get_current_user),
    conn=Depends(get_db),
):
    trades = list_trades(conn, user.id)
    return templates.TemplateResponse(
        "portfolio/history.html",
        {"request": request, "user": user, "trades": trades},
    )

