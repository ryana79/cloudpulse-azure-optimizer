from datetime import date

from services.demo_window import align_demo_window


def test_align_demo_window_moves_newest_cost_to_today() -> None:
    costs = [
        {"date": "2026-01-02", "cost": 12.4, "service": "Compute"},
        {"date": "2026-01-21", "cost": 12.3, "service": "Compute"},
        {"date": "2026-01-19", "cost": 58.2, "service": "Compute"},
    ]
    metrics = [
        {
            "name": "vm-demo",
            "samples": [
                {"timestamp": "2026-01-18T00:00:00", "value": 7.0},
                {"timestamp": "2026-01-19T00:00:00", "value": 5.0},
            ],
        }
    ]

    shifted_costs, shifted_metrics = align_demo_window(
        costs, metrics, today=date(2026, 8, 25)
    )

    dates = [item["date"] for item in shifted_costs]
    assert max(dates) == "2026-08-25"
    assert "2026-08-23" in dates  # spike originally on 2026-01-19
    assert shifted_metrics[0]["samples"][1]["timestamp"].startswith("2026-08-23")
    assert costs[0]["date"] == "2026-01-02"  # originals are not mutated
