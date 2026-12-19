import json
import unittest
from datetime import date
from unittest.mock import patch

from engine.forecast import aws_costs, evaluate


class TestForecast(unittest.TestCase):
    def test_rolling(self):
        records = [{"date": f"2026-01-{i:02}", "cost": i} for i in range(1, 9)]
        result = evaluate(records)
        self.assertEqual(result["mae"], 4)
        self.assertEqual(result["previous_day_mae"], 1)
        self.assertEqual(result["seven_day_mean"], 5)
        with self.assertRaises(ValueError):
            evaluate(records[:4] + records[5:] + [{"date": "2026-01-09", "cost": 9}])

    @patch("engine.forecast.subprocess.check_output")
    def test_aws(self, command):
        rows = [{"TimePeriod": {"Start": f"2026-01-0{i}", "End": f"2026-01-{i+1:02}"},
                 "Total": {"UnblendedCost": {"Unit": "USD", "Amount": "2.5"}},
                 "Estimated": i == 9} for i in range(1, 10)]
        command.return_value = json.dumps({"ResultsByTime": rows})
        data = aws_costs(date(2026, 1, 1), date(2026, 1, 10))
        self.assertEqual(evaluate(data)["forecast_date"], "2026-01-09")
        self.assertEqual(evaluate(data)["mae"], 0)
        data["ResultsByTime"][0]["Total"]["UnblendedCost"]["Unit"] = "EUR"
        with self.assertRaises(ValueError):
            evaluate(data)
