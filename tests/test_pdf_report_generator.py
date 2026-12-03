from lifeledger_services import pdf_report_generator


def test_zero_renewal_cost_is_rendered_as_currency(monkeypatch):
    tables = []

    class CapturedTable:
        def __init__(self, data, **kwargs):
            tables.append(data)

        def setStyle(self, style):
            pass

    class CapturingDocument:
        def __init__(self, *args, **kwargs):
            pass

        def build(self, elements):
            pass

    monkeypatch.setattr(pdf_report_generator, "Table", CapturedTable)
    monkeypatch.setattr(pdf_report_generator, "SimpleDocTemplate", CapturingDocument)

    pdf_report_generator.PDFReportGenerator.generate_vault_report(
        workspace_name="Home",
        owner_name="Owner",
        metrics={},
        documents=[],
        deadlines=[{"title": "No-cost renewal", "renewal_cost": 0}],
    )

    assert tables[1][1][3] == "$0.00"
