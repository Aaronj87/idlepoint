"""Frontend regression checks (static source assertions)."""
from pathlib import Path

INDEX = Path(__file__).resolve().parent.parent / "templates" / "index.html"


def test_ui_uses_current_product_name():
    # Regression: the header wordmark still read "Idlepoint AI" after the
    # 2026-12-07 rename settled the product name as Idlepoint.
    html = INDEX.read_text()
    assert "Idle<span>point</span>" in html
    assert "Idlepoint <span>AI</span>" not in html
