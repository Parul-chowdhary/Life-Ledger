from lifeledger_services.pdf_report_generator import PDFReportGenerator


def test_pdf_report_escapes_markup_in_dynamic_header_values():
    pdf_bytes = PDFReportGenerator.generate_vault_report(
        workspace_name="Home <Vault> & Records",
        owner_name='<img src="x"> Owner',
        metrics={},
        documents=[],
        deadlines=[],
    )

    assert pdf_bytes.startswith(b"%PDF-")
