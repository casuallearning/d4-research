"""Phase 4: offline tests for HTML extraction. Live scraping is integration-only."""

from __future__ import annotations

from kb.scrape import html_to_text


def test_html_to_text_drops_scripts_and_keeps_paragraphs():
    html = """
    <html><head><style>body{}</style><script>alert(1)</script></head>
    <body>
      <nav>menu</nav>
      <h1>Whirlwind Build</h1>
      <p>This is the Whirlwind endgame guide for Barbarians.</p>
      <ul>
        <li>Use Royal Emerald in weapon</li>
        <li>Stack Critical Strike Damage</li>
      </ul>
      <footer>copyright</footer>
    </body></html>
    """
    text = html_to_text(html)
    assert "Whirlwind Build" in text
    assert "Royal Emerald in weapon" in text
    assert "alert(1)" not in text
    assert "menu" not in text
    assert "copyright" not in text


def test_html_to_text_handles_empty():
    assert html_to_text("<html></html>") == ""
