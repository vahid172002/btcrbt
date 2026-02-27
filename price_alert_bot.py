#!/usr/bin/env python3
"""Telegram bot for sudden price changes of top 10 cryptocurrencies by market cap."""

from __future__ import annotations

import logging
import os
import time
from dataclasses import dataclass
from typing import Dict, List

import requests

COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"


@dataclass
class Config:
    telegram_bot_token: str
    telegram_chat_id: str
    currency: str = "usd"
    check_interval_seconds: int = 60
    sudden_change_threshold_percent: float = 3.0
    request_timeout_seconds: int = 20

    @classmethod
    def from_env(cls) -> "Config":
        token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()

        if not token:
            raise ValueError("TELEGRAM_BOT_TOKEN is required.")
        if not chat_id:
            raise ValueError("TELEGRAM_CHAT_ID is required.")

        return cls(
            telegram_bot_token=token,
            telegram_chat_id=chat_id,
            currency=os.getenv("VS_CURRENCY", "usd").strip().lower() or "usd",
            check_interval_seconds=max(15, int(os.getenv("CHECK_INTERVAL_SECONDS", "60"))),
            sudden_change_threshold_percent=max(
                0.1, float(os.getenv("SUDDEN_CHANGE_THRESHOLD_PERCENT", "3.0"))
            ),
            request_timeout_seconds=max(5, int(os.getenv("REQUEST_TIMEOUT_SECONDS", "20"))),
        )


class CryptoPriceAlertBot:
    def __init__(self, config: Config) -> None:
        self.config = config
        self.last_prices: Dict[str, float] = {}
        self.session = requests.Session()

    def fetch_top_market_cap_coins(self) -> List[dict]:
        url = f"{COINGECKO_BASE_URL}/coins/markets"
        params = {
            "vs_currency": self.config.currency,
            "order": "market_cap_desc",
            "per_page": 10,
            "page": 1,
            "sparkline": "false",
            "price_change_percentage": "24h",
        }
        response = self.session.get(url, params=params, timeout=self.config.request_timeout_seconds)
        response.raise_for_status()
        return response.json()

    def send_telegram_message(self, message: str) -> None:
        url = f"https://api.telegram.org/bot{self.config.telegram_bot_token}/sendMessage"
        payload = {
            "chat_id": self.config.telegram_chat_id,
            "text": message,
            "parse_mode": "Markdown",
            "disable_web_page_preview": True,
        }
        response = self.session.post(url, json=payload, timeout=self.config.request_timeout_seconds)
        response.raise_for_status()

    def format_alert_message(self, coin: dict, previous_price: float, current_price: float) -> str:
        symbol = coin["symbol"].upper()
        name = coin["name"]
        price_change_percent = ((current_price - previous_price) / previous_price) * 100
        direction_emoji = "📈" if price_change_percent > 0 else "📉"

        return (
            f"{direction_emoji} *هشدار تغییر ناگهانی قیمت*\n"
            f"*{name}* (`{symbol}`)\n"
            f"قیمت قبلی: `{previous_price:,.4f} {self.config.currency.upper()}`\n"
            f"قیمت جدید: `{current_price:,.4f} {self.config.currency.upper()}`\n"
            f"درصد تغییر: *{price_change_percent:+.2f}%*"
        )

    def check_for_sudden_changes(self) -> None:
        coins = self.fetch_top_market_cap_coins()

        for coin in coins:
            coin_id = coin["id"]
            current_price = float(coin["current_price"])
            previous_price = self.last_prices.get(coin_id)

            if previous_price and previous_price > 0:
                change_percent = abs((current_price - previous_price) / previous_price) * 100

                if change_percent >= self.config.sudden_change_threshold_percent:
                    message = self.format_alert_message(coin, previous_price, current_price)
                    try:
                        self.send_telegram_message(message)
                        logging.info(
                            "Alert sent for %s (%s): %.2f%%",
                            coin["name"],
                            coin["symbol"].upper(),
                            change_percent,
                        )
                    except requests.RequestException as exc:
                        logging.error(
                            "Failed to send alert for %s (%s): %s",
                            coin["name"],
                            coin["symbol"].upper(),
                            exc,
                        )

            self.last_prices[coin_id] = current_price

    def run(self) -> None:
        logging.info(
            "Bot started: interval=%ss threshold=%.2f%% currency=%s",
            self.config.check_interval_seconds,
            self.config.sudden_change_threshold_percent,
            self.config.currency,
        )

        while True:
            try:
                self.check_for_sudden_changes()
            except requests.HTTPError as exc:
                logging.error("HTTP error while checking prices: %s", exc)
            except requests.RequestException as exc:
                logging.error("Network error while checking prices: %s", exc)
            except Exception:
                logging.exception("Unexpected error while running the bot")

            time.sleep(self.config.check_interval_seconds)


def main() -> None:
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO").upper(),
        format="%(asctime)s %(levelname)s %(message)s",
    )

    config = Config.from_env()
    bot = CryptoPriceAlertBot(config)
    bot.run()


if __name__ == "__main__":
    main()
