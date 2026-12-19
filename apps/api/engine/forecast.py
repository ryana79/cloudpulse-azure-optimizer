"""Next-day spend forecasts for Azure exports or AWS Cost Explorer."""
import argparse
import json
import math
import subprocess
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import mean


def daily(data):
    totals = defaultdict(float)
    if isinstance(data, list):
        for row in data:
            totals[date.fromisoformat(row["date"])] += float(row["cost"])
    else:
        if data.get("NextPageToken"):
            raise ValueError("Incomplete Cost Explorer export")
        for row in data["ResultsByTime"]:
            start = date.fromisoformat(row["TimePeriod"]["Start"])
            if date.fromisoformat(row["TimePeriod"]["End"]) != start + timedelta(days=1):
                raise ValueError("Expected daily results")
            cost = row["Total"]["UnblendedCost"]
            if cost["Unit"] != "USD" or start in totals:
                raise ValueError("Expected one USD total per day")
            if not row.get("Estimated", False):
                totals[start] = float(cost["Amount"])
    days = sorted(totals)
    if len(days) < 8 or (days[-1] - days[0]).days != len(days) - 1:
        raise ValueError("Supply at least eight consecutive complete days")
    if not all(math.isfinite(value) for value in totals.values()):
        raise ValueError("Invalid spend")
    return [(day, totals[day]) for day in days]


def evaluate(data):
    series = daily(data)
    values = [cost for _, cost in series]
    # Evaluate each forecast using only observations before its target date.
    errors = [mean(values[i-7:i]) - values[i] for i in range(7, len(values))]
    baseline = [values[i-1] - values[i] for i in range(7, len(values))]
    return {
        "forecast_date": (series[-1][0] + timedelta(days=1)).isoformat(),
        "seven_day_mean": round(mean(values[-7:]), 4),
        "previous_day": values[-1],
        "backtest_days": len(errors),
        "mae": round(mean(map(abs, errors)), 4),
        "rmse": round(math.sqrt(mean(e*e for e in errors)), 4),
        "previous_day_mae": round(mean(map(abs, baseline)), 4),
    }


def aws_costs(start, end):
    return json.loads(subprocess.check_output([
        "aws", "ce", "get-cost-and-usage", "--time-period",
        f"Start={start.isoformat()},End={end.isoformat()}", "--granularity",
        "DAILY", "--metrics", "UnblendedCost", "--output", "json", "--no-cli-pager",
    ]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--file", type=Path)
    source.add_argument("--aws", nargs=2, type=date.fromisoformat, metavar=("START", "END"))
    args = parser.parse_args()
    records = aws_costs(*args.aws) if args.aws else json.loads(args.file.read_text())
    print(json.dumps(evaluate(records), indent=2))
