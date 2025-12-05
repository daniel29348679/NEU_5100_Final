from typing import Dict, List

from app.domain.models import PnL
from app.repo import trading_repo, user_repo


class PortfolioService:
    def get_portfolio(
        self,
        conn,
        user_id: int,
        current_prices: Dict[str, float],
    ) -> Dict:
        account = user_repo.get_account(conn, user_id)
        holdings = trading_repo.get_holdings(conn, user_id)
        total_unrealized = 0.0
        total_value = account.cash_balance
        detailed = []

        for h in holdings:
            price = current_prices.get(h.symbol, h.avg_cost)
            market_value = h.quantity * price
            unrealized = (price - h.avg_cost) * h.quantity
            total_unrealized += unrealized
            total_value += market_value
            detailed.append(
                {
                    "symbol": h.symbol,
                    "quantity": h.quantity,
                    "avg_cost": h.avg_cost,
                    "price": price,
                    "market_value": market_value,
                    "unrealized_pnl": unrealized,
                }
            )

        pnl = PnL(realized=0.0, unrealized=total_unrealized, total=total_unrealized)
        return {
            "cash": account.cash_balance,
            "holdings": detailed,
            "pnl": pnl,
            "total_value": total_value,
        }

