from dataclasses import dataclass
import logging
from typing import Dict, List, Tuple

from app.config import settings
from app.domain.models import PnL, Side, Trade, ValidationError
from app.repo import trading_repo, user_repo


@dataclass
class TradeValidationResult:
    valid: bool
    errors: List[ValidationError]


logger = logging.getLogger(__name__)


class TradeService:
    def __init__(self) -> None:
        self.fee_bps = settings.trading_fee_bps

    def validate_market_buy(self, quote_amount: float, price: float, cash_balance: float) -> TradeValidationResult:
        errors: List[ValidationError] = []
        if quote_amount <= 0:
            errors.append(ValidationError(field="quote_amount", message="Amount must be positive"))
        if price <= 0:
            errors.append(ValidationError(field="price", message="Invalid price"))
        if quote_amount > cash_balance:
            errors.append(ValidationError(field="quote_amount", message="Insufficient cash"))
        return TradeValidationResult(valid=not errors, errors=errors)

    def validate_market_sell(self, base_qty: float, holding_qty: float) -> TradeValidationResult:
        errors: List[ValidationError] = []
        if base_qty <= 0:
            errors.append(ValidationError(field="base_qty", message="Quantity must be positive"))
        if base_qty > holding_qty:
            errors.append(ValidationError(field="base_qty", message="Insufficient holdings"))
        return TradeValidationResult(valid=not errors, errors=errors)

    def _fee_from_quote(self, quote_amount: float) -> float:
        return quote_amount * (self.fee_bps / 10000.0)

    def execute_market_buy(
        self,
        conn,
        user_id: int,
        symbol: str,
        quote_amount: float,
        price: float,
    ) -> Tuple[Trade, PnL]:
        account = user_repo.get_account(conn, user_id)
        validation = self.validate_market_buy(quote_amount, price, account.cash_balance)
        if not validation.valid:
            logger.warning("Invalid market buy for user %s: %s", user_id, validation.errors)
            raise ValueError(validation.errors[0].message)
        base_qty = quote_amount / price
        fee = self._fee_from_quote(quote_amount)
        total_cost = quote_amount + fee
        new_cash = account.cash_balance - total_cost
        user_repo.update_account_balance(conn, user_id, new_cash)

        holding = trading_repo.get_holding(conn, user_id, symbol)
        if holding:
            new_qty = holding.quantity + base_qty
            new_cost_basis_total = holding.avg_cost * holding.quantity + quote_amount
            new_avg_cost = new_cost_basis_total / new_qty
        else:
            new_qty = base_qty
            new_avg_cost = price
        trading_repo.upsert_holding(conn, user_id, symbol, new_qty, new_avg_cost)

        trade = trading_repo.create_trade(
            conn,
            user_id=user_id,
            symbol=symbol,
            side=Side.BUY,
            base_qty=base_qty,
            price=price,
            fee=fee,
            quote_total=quote_amount,
        )

        unrealized = (price - new_avg_cost) * new_qty
        pnl = PnL(realized=0.0, unrealized=unrealized, total=unrealized)
        return trade, pnl

    def execute_market_sell(
        self,
        conn,
        user_id: int,
        symbol: str,
        base_qty: float,
        price: float,
    ) -> Tuple[Trade, PnL]:
        holding = trading_repo.get_holding(conn, user_id, symbol)
        if not holding:
            logger.warning("Invalid market sell for user %s: no holdings for %s", user_id, symbol)
            raise ValueError("No holdings for symbol")
        validation = self.validate_market_sell(base_qty, holding.quantity)
        if not validation.valid:
            logger.warning("Invalid market sell for user %s: %s", user_id, validation.errors)
            raise ValueError(validation.errors[0].message)
        quote_amount = base_qty * price
        fee = self._fee_from_quote(quote_amount)
        proceeds = quote_amount - fee

        account = user_repo.get_account(conn, user_id)
        new_cash = account.cash_balance + proceeds
        user_repo.update_account_balance(conn, user_id, new_cash)

        remaining_qty = holding.quantity - base_qty
        if remaining_qty <= 0:
            trading_repo.delete_holding(conn, user_id, symbol)
        else:
            trading_repo.upsert_holding(conn, user_id, symbol, remaining_qty, holding.avg_cost)

        trade = trading_repo.create_trade(
            conn,
            user_id=user_id,
            symbol=symbol,
            side=Side.SELL,
            base_qty=base_qty,
            price=price,
            fee=fee,
            quote_total=quote_amount,
        )

        realized = (price - holding.avg_cost) * base_qty
        unrealized = (price - holding.avg_cost) * remaining_qty
        pnl = PnL(realized=realized, unrealized=unrealized, total=realized + unrealized)
        return trade, pnl
