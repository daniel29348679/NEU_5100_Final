import logging

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.routes import auth, markets, portfolio, trade
from app.services.market_service import MarketDataService

logging.basicConfig(level=logging.INFO)

templates = Jinja2Templates(directory="app/templates")

app = FastAPI(title="Crypto Paper Trading Platform")

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    same_site="lax",
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.on_event("startup")
def startup_event() -> None:
    market_service = MarketDataService()
    market_service.start_background_sampling()


@app.get("/", response_class=HTMLResponse)
def landing(request: Request):
    return templates.TemplateResponse("landing.html", {"request": request})


app.include_router(auth.router)
app.include_router(markets.router)
app.include_router(trade.router)
app.include_router(portfolio.router)
