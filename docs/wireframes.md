# Wireframes and UX Flow

Wireframes are approximate and expressed in ASCII for simplicity.

## Landing Page (`/`)

```text
--------------------------------------------------------
| Header: Paper Crypto | Markets | Portfolio | Login   |
--------------------------------------------------------
|  Practice Crypto Trading with Virtual Funds          |
|  [ Get Started ]   [ Already have an account? ]      |
--------------------------------------------------------
|  Disclaimer: paper trading only, no real funds.      |
--------------------------------------------------------
```

## Register (`/register`)

```text
--------------------------------------------------------
| Register                                              |
| Email:        [_______________________]               |
| Password:     [_______________________]               |
| [ Create Account ]                                    |
| Error banner (if email exists)                        |
--------------------------------------------------------
```

## Login (`/login`)

```text
--------------------------------------------------------
| Login                                                 |
| Email:        [_______________________]               |
| Password:     [_______________________]               |
| [ Log In ]                                            |
| Error banner (if invalid credentials)                 |
--------------------------------------------------------
```

## Markets Dashboard (`/markets`)

```text
--------------------------------------------------------
| Markets                                              |
| (Optional warning: using mock prices)                |
--------------------------------------------------------
| Symbol | Price (USDT) | Actions                      |
|  BTC   |   50,123.45  | [ View ]                     |
|  ETH   |    2,345.67  | [ View ]                     |
|  SOL   |      98.76   | [ View ]                     |
--------------------------------------------------------
```

## Symbol Detail (`/symbol/{symbol}`)

```text
--------------------------------------------------------
| BTC Market                                           |
| Current price: 50,123.45 USDT (source: live/mock)    |
| Warning if using mock prices                         |
--------------------------------------------------------
| Market Buy             | Market Sell                 |
| Amount (USDT): [____]  | Qty (BTC): [____]           |
| [ Buy BTC ]            | [ Sell BTC ]                |
--------------------------------------------------------
| Alerts: success or error messages                    |
--------------------------------------------------------
| 24h Price Chart (simple sparkline)                   |
| [ | | ||| |||| ||| | ]                               |
--------------------------------------------------------
```

## Portfolio (`/portfolio`)

```text
--------------------------------------------------------
| Portfolio                                            |
| Cash balance: 9,500.00 USDT                         |
| Total value: 10,200.00 USDT                         |
| Unrealized PnL: +200.00 USDT                        |
--------------------------------------------------------
| Holdings                                             |
| Symbol | Qty     | Avg Cost | Price | Value | PnL    |
| BTC    | 0.100000| 50,000   | 50,500| 5,050 | +50    |
| ETH    | 1.000000| 2,300    | 2,350 | 2,350 | +50    |
--------------------------------------------------------
| Settings                                             |
| [ Reset Account ] (confirmation dialog)             |
--------------------------------------------------------
```

## Trade History (`/history`)

```text
--------------------------------------------------------
| Trade History                                        |
--------------------------------------------------------
| Time                | Sym | Side | Qty    | Price    |
| 2024-05-01 10:00    | BTC | BUY  | 0.10   | 50,000   |
| 2024-05-02 12:00    | BTC | SELL | 0.05   | 51,000   |
--------------------------------------------------------
```

## Demo Journey (10–12 Minutes)

1. Landing page: explain problem and goals.
2. Register a new user and emphasize virtual balance.
3. Show markets dashboard and explain live vs mock prices banner.
4. Open BTC symbol detail page and place a small market buy.
5. Show portfolio page: updated cash, holdings, and unrealized PnL.
6. Place a market sell from the symbol page and show updated portfolio.
7. Open trade history to review executed trades and fees.
8. Demonstrate reset account and verify portfolio resets.
9. Briefly mention architecture and quote provider fallback.

