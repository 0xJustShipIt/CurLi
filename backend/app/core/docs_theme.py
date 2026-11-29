"""Minimalist Scalar API Reference renderer with a pastel caffeine palette."""

import json

from fastapi.responses import HTMLResponse, Response

# Bespoke minimalist vector cup mark (oat-milk cream & pastel caramel on cocoa).
FAVICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="16" fill="#3e2b23"/>
  <path d="M23.5 22c0-2.5 2.5-3 2.5-5.5M31.5 22c0-2.5 2.5-3 2.5-5.5"
        fill="none" stroke="#d69b72" stroke-width="3.4" stroke-linecap="round"/>
  <path d="M16 28h23v11c0 6.5-5 11.5-11.5 11.5S16 45.5 16 39V28z" fill="#faf4ec"/>
  <path d="M39 30.5h4.5a4.5 4.5 0 0 1 0 9H39"
        fill="none" stroke="#faf4ec" stroke-width="3.8"
        stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M18 53.5h19" fill="none" stroke="#d69b72" stroke-width="3.2" stroke-linecap="round"/>
</svg>"""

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


def render_favicon() -> Response:
    """Serve the minimalist SVG favicon."""
    return Response(
        content=FAVICON_SVG,
        media_type="image/svg+xml",
        headers={"Cache-Control": "public, max-age=86400"},
    )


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
  <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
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
