"""Minimalist Scalar API Reference renderer with a pastel caffeine palette."""

import json

from fastapi.responses import HTMLResponse

# Minimal inline SVG monogram favicon (pastel cream & caramel, no external assets).
_FAVICON_URL = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect width='64' height='64' rx='14' fill='%23faf4ec'/%3E"
    "%3Ctext x='50%25' y='54%25' dominant-baseline='middle' text-anchor='middle' "
    "fill='%23b87a56' font-family='system-ui,sans-serif' "
    "font-weight='700' font-size='34'%3EC%3C/text%3E"
    "%3C/svg%3E"
)

_PASTEL_CAFFEINE_CSS = """
.light-mode,
:root {
  /* Oat milk & latte cream surfaces */
  --scalar-background-1: #faf4ec;
  --scalar-background-2: #f3eadf;
  --scalar-background-3: #ebe0d2;
  --scalar-background-accent: #ead9c7;

  /* Roasted cocoa & cinnamon typography */
  --scalar-color-1: #3e2b23;
  --scalar-color-2: #7a5e50;
  --scalar-color-3: #a88e7d;
  --scalar-color-accent: #b87a56;

  /* Soft wafer borders */
  --scalar-border-color: #e4d5c6;

  /* Pastel caffeine semantic tones */
  --scalar-color-green: #6f9e7e;
  --scalar-color-red: #c9776e;
  --scalar-color-yellow: #c89f65;
  --scalar-color-blue: #7b93ad;
  --scalar-color-orange: #c68b67;
  --scalar-color-purple: #9c8299;

  /* Sidebar */
  --scalar-sidebar-background-1: #f5ede2;
  --scalar-sidebar-color-1: #3e2b23;
  --scalar-sidebar-color-2: #7a5e50;
  --scalar-sidebar-color-active: #a36542;
  --scalar-sidebar-item-hover-background: #ece1d3;
  --scalar-sidebar-item-active-background: #e5d5c3;
  --scalar-sidebar-border-color: #e4d5c6;

  /* Typography & shape */
  --scalar-font: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  --scalar-font-code: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  --scalar-radius: 10px;
  --scalar-radius-lg: 14px;
}

.scalar-api-client__header,
.scalar-card {
  border-color: #e4d5c6;
}
"""


def render_api_docs(*, openapi_url: str, title: str) -> HTMLResponse:
    """Render minimalist Scalar API Reference docs with a pastel caffeine palette."""
    config = {
        "url": openapi_url,
        "theme": "none",
        "darkMode": False,
        "hideDarkModeToggle": True,
        "hideModels": True,
        "customCss": _PASTEL_CAFFEINE_CSS,
    }
    config_json = json.dumps(config)

    html = f"""<!doctype html>
<html lang="en">
<head>
  <title>{title}</title>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <link rel="icon" href="{_FAVICON_URL}" />
  <style>
    html, body {{
      margin: 0;
      padding: 0;
      background-color: #faf4ec;
    }}
  </style>
</head>
<body>
  <div id="app"></div>
  <script src="https://cdn.jsdelivr.net/npm/@scalar/api-reference"></script>
  <script>
    Scalar.createApiReference('#app', {config_json});
  </script>
</body>
</html>
"""
    return HTMLResponse(content=html)
