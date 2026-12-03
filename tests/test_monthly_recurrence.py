from datetime import date

from lifeledger_services.rrule_engine import RecurrenceRule


def test_monthly_occurrences_preserve_anchor_day_after_short_months():
    rule = RecurrenceRule(freq="MONTHLY")

    occurrences = list(
        rule.generate_occurrences(date(2025, 1, 31), max_occurrences=4)
    )

    assert occurrences == [
        date(2025, 1, 31),
        date(2025, 2, 28),
        date(2025, 3, 31),
        date(2025, 4, 30),
    ]


def test_monthly_occurrences_preserve_anchor_day_in_leap_year():
    rule = RecurrenceRule(freq="MONTHLY")

    occurrences = list(
        rule.generate_occurrences(date(2024, 1, 31), max_occurrences=3)
    )

    assert occurrences == [
        date(2024, 1, 31),
        date(2024, 2, 29),
        date(2024, 3, 31),
    ]
