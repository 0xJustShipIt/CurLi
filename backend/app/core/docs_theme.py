"""Custom caffeine-themed Swagger UI renderer for CurLi."""

from typing import Any

from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse

# Inline SVG coffee-cup favicon so there are zero external asset dependencies.
_COFFEE_FAVICON_URL = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect width='64' height='64' rx='14' fill='%2316110e'/%3E"
    "%3Ctext x='50%25' y='54%25' dominant-baseline='middle' text-anchor='middle' "
    "font-size='36'%3E%E2%98%95%3C/text%3E"
    "%3C/svg%3E"
)

_CAFFEINE_BANNER_HTML = """
<div class="curli-coffee-bar">
  <div class="curli-coffee-bar__inner">
    <span class="curli-coffee-bar__brand">
      <span class="curli-coffee-bar__cup">☕</span>
      <strong>CurLi</strong>
      <span class="curli-coffee-bar__pill">Dark Roast API</span>
    </span>
    <span class="curli-coffee-bar__meta">
      <span class="curli-coffee-bar__pill curli-coffee-bar__pill--free">$0 Free-Tier</span>
      <a href="https://github.com/0xJustShipIt/CurLi" target="_blank" rel="noopener">GitHub ↗</a>
    </span>
  </div>
</div>
"""

_CAFFEINE_CSS = """
<style>
  :root {
    --espresso-bg: #140f0c;
    --roast-surface: #1e1612;
    --roast-elevated: #281e18;
    --roast-border: #3c2d24;
    --cream-text: #f4eadc;
    --latte-muted: #c2b09e;
    --crema-accent: #d99b52;
    --crema-bright: #edb879;
    --matcha-get: #74b286;
    --roast-code: #0f0b09;
  }

  html, body {
    margin: 0;
    padding: 0;
    background: radial-gradient(circle at top right, #231813 0%, var(--espresso-bg) 55%);
    color: var(--cream-text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    min-height: 100vh;
  }

  /* Slim custom header bar replacing default Swagger green topbar */
  .curli-coffee-bar {
    background: rgba(20, 15, 12, 0.92);
    border-bottom: 1px solid var(--roast-border);
    backdrop-filter: blur(8px);
    position: sticky;
    top: 0;
    z-index: 100;
  }
  .curli-coffee-bar__inner {
    max-width: 1460px;
    margin: 0 auto;
    padding: 12px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  .curli-coffee-bar__brand {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    font-size: 16px;
    color: var(--cream-text);
    letter-spacing: 0.2px;
  }
  .curli-coffee-bar__cup {
    font-size: 20px;
  }
  .curli-coffee-bar__meta {
    display: inline-flex;
    align-items: center;
    gap: 14px;
    font-size: 13px;
  }
  .curli-coffee-bar__meta a {
    color: var(--crema-bright);
    text-decoration: none;
    font-weight: 600;
  }
  .curli-coffee-bar__meta a:hover {
    text-decoration: underline;
  }
  .curli-coffee-bar__pill {
    background: rgba(217, 155, 82, 0.16);
    color: var(--crema-bright);
    border: 1px solid rgba(217, 155, 82, 0.35);
    border-radius: 999px;
    padding: 2px 10px;
    font-size: 12px;
    font-weight: 600;
  }
  .curli-coffee-bar__pill--free {
    background: rgba(116, 178, 134, 0.14);
    color: #9be0ae;
    border-color: rgba(116, 178, 134, 0.35);
  }

  /* Hide default Swagger UI topbar */
  .swagger-ui .topbar {
    display: none;
  }

  /* Global text & layout cleanup */
  .swagger-ui,
  .swagger-ui .info .title,
  .swagger-ui .info p,
  .swagger-ui .info li,
  .swagger-ui .opblock-tag,
  .swagger-ui table thead tr th,
  .swagger-ui table thead tr td,
  .swagger-ui .parameter__name,
  .swagger-ui .response-col_status,
  .swagger-ui .response-col_description,
  .swagger-ui .tab li button.tablinks,
  .swagger-ui label {
    color: var(--cream-text);
  }

  .swagger-ui .info {
    margin: 28px 0 18px;
  }
  .swagger-ui .info .title {
    font-size: 32px;
    font-weight: 800;
    letter-spacing: -0.3px;
  }
  .swagger-ui .info .title small {
    background: var(--crema-accent);
    color: var(--espresso-bg);
    border-radius: 999px;
    padding: 3px 10px;
    vertical-align: middle;
  }
  .swagger-ui .info .title small pre {
    color: var(--espresso-bg);
    font-weight: 700;
  }
  .swagger-ui .info .base-url,
  .swagger-ui .opblock-tag small,
  .swagger-ui .parameter__type,
  .swagger-ui .parameter__in,
  .swagger-ui .prop-format {
    color: var(--latte-muted);
  }
  .swagger-ui a,
  .swagger-ui .info a {
    color: var(--crema-bright);
  }
  .swagger-ui .markdown code,
  .swagger-ui .renderedMarkdown code {
    background: var(--roast-elevated);
    color: var(--crema-bright);
    border: 1px solid var(--roast-border);
    border-radius: 5px;
    padding: 2px 6px;
  }

  /* Scheme container */
  .swagger-ui .scheme-container {
    background: transparent;
    box-shadow: none;
    padding: 8px 0;
  }

  /* Tag headers */
  .swagger-ui .opblock-tag {
    border-bottom: 1px solid var(--roast-border);
    padding: 12px 4px;
    margin-bottom: 12px;
  }
  .swagger-ui .opblock-tag:hover {
    background: rgba(255, 255, 255, 0.02);
    border-radius: 8px;
  }

  /* Endpoint cards */
  .swagger-ui .opblock {
    background: var(--roast-surface);
    border-radius: 12px;
    border: 1px solid var(--roast-border);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.28);
    overflow: hidden;
    margin-bottom: 16px;
  }
  .swagger-ui .opblock.opblock-post {
    background: rgba(217, 155, 82, 0.07);
    border-color: rgba(217, 155, 82, 0.42);
  }
  .swagger-ui .opblock.opblock-post .opblock-summary-method {
    background: var(--crema-accent);
    color: var(--espresso-bg);
    border-radius: 7px;
    font-weight: 800;
  }
  .swagger-ui .opblock.opblock-get {
    background: rgba(116, 178, 134, 0.07);
    border-color: rgba(116, 178, 134, 0.4);
  }
  .swagger-ui .opblock.opblock-get .opblock-summary-method {
    background: var(--matcha-get);
    color: var(--espresso-bg);
    border-radius: 7px;
    font-weight: 800;
  }
  .swagger-ui .opblock .opblock-summary-path {
    color: var(--cream-text);
    font-weight: 600;
  }
  .swagger-ui .opblock .opblock-summary-description {
    color: var(--latte-muted);
  }
  .swagger-ui .opblock .opblock-section-header {
    background: var(--roast-elevated);
    border-top: 1px solid var(--roast-border);
    border-bottom: 1px solid var(--roast-border);
    box-shadow: none;
  }
  .swagger-ui .opblock .opblock-section-header h4 {
    color: var(--crema-bright);
  }
  .swagger-ui .opblock-description-wrapper,
  .swagger-ui .opblock-external-docs-wrapper,
  .swagger-ui .opblock-title_normal {
    color: var(--cream-text);
  }

  /* Inputs & selects */
  .swagger-ui input[type="text"],
  .swagger-ui textarea,
  .swagger-ui select {
    background: var(--roast-code);
    color: var(--cream-text);
    border: 1px solid var(--roast-border);
    border-radius: 8px;
  }
  .swagger-ui input[type="text"]:focus,
  .swagger-ui textarea:focus,
  .swagger-ui select:focus {
    outline: none;
    border-color: var(--crema-accent);
  }

  /* Buttons */
  .swagger-ui .btn {
    border-radius: 8px;
    box-shadow: none;
    font-weight: 600;
  }
  .swagger-ui .btn.execute {
    background: var(--crema-accent);
    border-color: var(--crema-accent);
    color: var(--espresso-bg);
    font-weight: 800;
  }
  .swagger-ui .btn.execute:hover {
    background: var(--crema-bright);
    border-color: var(--crema-bright);
  }
  .swagger-ui .btn.cancel,
  .swagger-ui .try-out__btn {
    border-color: var(--crema-accent);
    color: var(--crema-bright);
    background: transparent;
  }
  .swagger-ui .copy-to-clipboard {
    background: var(--roast-elevated);
    border-radius: 6px;
  }

  /* Code blocks & models */
  .swagger-ui .highlight-code pre,
  .swagger-ui .microlight,
  .swagger-ui pre.example {
    background: var(--roast-code) !important;
    color: var(--cream-text);
    border: 1px solid var(--roast-border);
    border-radius: 8px;
  }
  .swagger-ui .model-box,
  .swagger-ui .responses-inner h4,
  .swagger-ui .responses-inner h5 {
    color: var(--cream-text);
  }
  .swagger-ui .model-box {
    background: var(--roast-surface);
    border-radius: 8px;
  }
  .swagger-ui .model {
    color: var(--cream-text);
  }
  .swagger-ui .prop-type {
    color: var(--crema-bright);
  }
  .swagger-ui svg.arrow {
    fill: var(--latte-muted);
  }
  .swagger-ui .opblock-summary-control:focus {
    outline: none;
  }
</style>
"""


def render_caffeine_swagger_ui(
    *,
    openapi_url: str,
    title: str,
    swagger_ui_parameters: dict[str, Any] | None = None,
) -> HTMLResponse:
    """Render FastAPI's Swagger UI with a decluttered, espresso-themed dark UI."""
    response = get_swagger_ui_html(
        openapi_url=openapi_url,
        title=title,
        swagger_favicon_url=_COFFEE_FAVICON_URL,
        swagger_ui_parameters=swagger_ui_parameters,
    )
    html = bytes(response.body).decode("utf-8")
    html = html.replace("</head>", f"{_CAFFEINE_CSS}\n</head>", 1)
    html = html.replace("<body>", f"<body>\n{_CAFFEINE_BANNER_HTML}", 1)
    return HTMLResponse(content=html, status_code=response.status_code)
