import unittest

from bot.exceptions import ValidationError
from bot.orders import build_order_payload


class OrderValidationTests(unittest.TestCase):
    def test_market_order_payload(self):
        payload = build_order_payload("btcusdt", "buy", "market", "0.001")

        self.assertEqual(payload["symbol"], "BTCUSDT")
        self.assertEqual(payload["side"], "BUY")
        self.assertEqual(payload["type"], "MARKET")
        self.assertNotIn("price", payload)

    def test_limit_order_requires_price(self):
        with self.assertRaises(ValidationError):
            build_order_payload("BTCUSDT", "BUY", "LIMIT", "0.001")

    def test_stop_order_contains_stop_price(self):
        payload = build_order_payload(
            "ETHUSDT",
            "SELL",
            "STOP",
            "0.01",
            price="3400",
            stop_price="3450",
        )

        self.assertEqual(payload["type"], "STOP")
        self.assertEqual(str(payload["stopPrice"]), "3450")
        self.assertEqual(payload["timeInForce"], "GTC")


if __name__ == "__main__":
    unittest.main()

