# Stock Funding Bot

Telegram bot for checking stock-perpetual prices and funding data from:

- MEXC
- Ourbit

Telegram bot username:

- `@stockfundingbot`

The bot is built with `aiogram` and returns a table with:

- stock symbol
- exchange
- price
- funding rate
- funding interval

## What The Bot Does

When a user presses the `Get stock funding` button, the bot:

1. hides the keyboard while the request is running
2. fetches the configured stock-perpetual contracts from MEXC and Ourbit
3. formats the result into Telegram-friendly tables
4. sends the result in multiple messages if needed
5. restores the keyboard after the response finishes

Only one funding request can run at a time per chat.

## Current Watchlist

The current default watchlist is:

- `NVDA`
- `TSLA`
- `AAPL`
- `META`
- `GOOGL`
- `AMZN`
- `MSFT`
- `AMD`
- `INTC`
- `COIN`
- `PLTR`
- `HOOD`
- `MSTR`
- `ORCL`
- `AVGO`
- `TSM`
- `NFLX`
- `CSCO`
- `IBM`
- `GE`
- `PEP`
- `QQQ`

These symbols were kept only if they are tradable on both Ourbit and MEXC.

## Project Structure

```text
src/fundingbot/
  bot/
    handlers.py       Telegram handlers
    keyboards.py      Reply keyboard button
  exchanges/
    base.py           Exchange client interface
    mexc.py           MEXC adapter
    ourbit.py         Ourbit adapter
  services/
    funding.py        Fetch orchestration, pacing, and error handling
  catalog.py          Stock list and exchange-specific symbol mapping
  config.py           Environment loading
  formatters.py       Telegram table formatting and paging
  logging_config.py   Console logging setup
  main.py             App startup and polling
  __main__.py         `python -m fundingbot` entrypoint
```

## How It Works

### Exchange Adapters

Each exchange has its own adapter:

- [mexc.py](d:/fundingbot/src/fundingbot/exchanges/mexc.py)
- [ourbit.py](d:/fundingbot/src/fundingbot/exchanges/ourbit.py)

This is important because symbol names are not always the same across exchanges.

Examples:

- `NVDA` -> MEXC uses `NVIDIA_USDT`, Ourbit uses `NVDA_USDT`
- `AAPL` -> MEXC uses `AAPLSTOCK_USDT`, Ourbit uses `AAPL_USDT`
- `HOOD` -> MEXC uses `ROBINHOOD_USDT`, Ourbit uses `HOOD_USDT`

### Watchlist Mapping

The watchlist is configured in [catalog.py](d:/fundingbot/src/fundingbot/catalog.py).

There are two important parts:

- `TOKEN_CATALOG`: maps each stock to its exchange-specific contract symbols
- `DEFAULT_WATCHLIST`: defines which stocks are shown when the user presses the button

### Request Flow

The main flow is:

1. Telegram handler receives button press
2. handler blocks duplicate requests in the same chat
3. service fetches stock data with pacing to reduce exchange rate-limit errors
4. formatter builds table pages
5. bot sends one or more Telegram messages

## Requirements

- Python `3.11+`
- Telegram bot token
- Internet access to:
  - Telegram Bot API
  - MEXC public futures API
  - Ourbit public futures API

## Installation

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

If `python` is not available on your machine, install Python 3.11+ first.

## Environment Setup

Create `.env` from `.env.example`:

```powershell
Copy-Item .env.example .env
```

Set your Telegram bot token:

```env
BOT_TOKEN=your_real_bot_token_here
```

## Running The Bot

Start the bot with:

```powershell
python -m fundingbot
```

The startup entrypoint is:

- [__main__.py](d:/fundingbot/src/fundingbot/__main__.py)
- [main.py](d:/fundingbot/src/fundingbot/main.py)

## Using The Bot In Telegram

Open:

- `@stockfundingbot`

Then:

1. send `/start`
2. press `Get stock funding`
3. wait for the loading message
4. receive the funding tables

While a request is running:

- the keyboard is removed
- the same chat cannot trigger another request

## Example Output

```text
Stock Perpetuals

STOCK  EXCHANGE  PRICE    FUNDING RATE  INTERVAL
NVDA   MEXC      177.45   0.0488%       8h
NVDA   OURBIT    177.35   0.0000%       8h
AAPL   MEXC      258.91  -0.0200%       8h
AAPL   OURBIT    258.56   0.0000%       8h
```

The bot may send several messages instead of one if the watchlist is too large for Telegram’s message limit.

## Funding Interval

The bot currently shows funding interval as `8h`.

This is set in the exchange adapters:

- [mexc.py](d:/fundingbot/src/fundingbot/exchanges/mexc.py)
- [ourbit.py](d:/fundingbot/src/fundingbot/exchanges/ourbit.py)

## Rate Limits And Reliability

Both exchanges may return temporary errors such as:

- `Requests are too frequent, please try again later`
- `Request frequently too fast!`

To reduce that:

- requests are paced instead of blasted at once
- failed requests are retried
- long output is split across multiple Telegram messages

Even with retries, public exchange endpoints can still rate-limit sometimes.

## How To Add More Stocks

Edit [catalog.py](d:/fundingbot/src/fundingbot/catalog.py).

Add a new mapping to `TOKEN_CATALOG`, for example:

```python
"AMD": {
    "mexc": "AMDSTOCK_USDT",
    "ourbit": "AMD_USDT",
}
```

Then add the symbol to `DEFAULT_WATCHLIST`:

```python
DEFAULT_WATCHLIST = [
    "NVDA",
    "TSLA",
    "AAPL",
    "AMD",
]
```

Important:

- only add symbols that exist on both exchanges if you want two-sided parsing
- exchange symbol names may differ, so verify both contract names first

## Development Notes

Useful files:

- [handlers.py](d:/fundingbot/src/fundingbot/bot/handlers.py)
- [keyboards.py](d:/fundingbot/src/fundingbot/bot/keyboards.py)
- [funding.py](d:/fundingbot/src/fundingbot/services/funding.py)
- [formatters.py](d:/fundingbot/src/fundingbot/formatters.py)
- [catalog.py](d:/fundingbot/src/fundingbot/catalog.py)

Dependencies are declared in [pyproject.toml](d:/fundingbot/pyproject.toml).

## Troubleshooting

### Bot starts but Telegram requests fail

This is usually a connectivity problem to Telegram, not a code issue.

### Some rows show `n/a`

That usually means:

- exchange rate limit
- temporary API failure
- symbol unavailable at that moment

Check the console logs. The bot logs the real exchange error.

### Telegram says `message is too long`

The project already splits long responses into multiple messages. If this happens again after future changes, reduce rows per page in [formatters.py](d:/fundingbot/src/fundingbot/formatters.py).

### The button should not be clickable during loading

This is already handled by removing the reply keyboard while the request is running and restoring it afterward.

## License / Ownership

This repository currently does not define a license file. Add one if you plan to distribute the project publicly.
