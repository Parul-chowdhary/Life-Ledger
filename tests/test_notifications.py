from lifeledger_services.notification_service import NotificationService


def test_render_email_html_escapes_dynamic_text():
    html = NotificationService.render_email_html(
        '<img src=x onerror="alert(1)"> & renewal',
        "2026-01-01<script>",
        5,
        12.5,
    )

    assert "<img" not in html
    assert "&lt;img src=x onerror=&quot;alert(1)&quot;&gt; &amp; renewal" in html
    assert "2026-01-01&lt;script&gt;" in html
