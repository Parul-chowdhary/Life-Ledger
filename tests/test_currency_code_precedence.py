import pytest

from lifeledger_services.currency_normalizer import CurrencyNormalizer


@pytest.mark.parametrize(
    ("text", "expected_currency"),
    [
        ("CAD $ 12.00", "CAD"),
        ("AUD $12.00", "AUD"),
        ("USD $12.00", "USD"),
        ("$12.00", "USD"),
        ("€12.00", "EUR"),
    ],
)
def test_explicit_currency_codes_take_precedence_over_symbols(text, expected_currency):
    summary = CurrencyNormalizer.extract_financial_summary(text)

    assert summary["currency"] == expected_currency
