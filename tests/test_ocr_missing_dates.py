from lifeledger_services.ocr_service import OCRService


def _expiry_field(result):
    return next(field for field in result["fields"] if field["key"] == "expiry_date")


def test_missing_expiry_date_is_not_fabricated():
    result = OCRService.parse_document(b"Receipt without a date", "receipt.txt", "text/plain")

    expiry_field = _expiry_field(result)

    assert expiry_field["value"] is None
    assert expiry_field["confidence"] == 0.0
    assert result["overall_confidence"] < 0.92


def test_detected_expiry_date_keeps_extraction_confidence():
    result = OCRService.parse_document(
        b"Renewal date: 2030-12-01",
        "receipt.txt",
        "text/plain",
    )

    expiry_field = _expiry_field(result)

    assert expiry_field["value"] == "2030-12-01"
    assert expiry_field["confidence"] == 0.91


def test_invalid_calendar_date_is_not_reported_as_expiry():
    result = OCRService.parse_document(
        b"Renewal date: 2026-02-31",
        "receipt.txt",
        "text/plain",
    )

    expiry_field = _expiry_field(result)

    assert expiry_field["value"] is None
    assert expiry_field["confidence"] == 0.0
