"""Minimalist espresso-themed Swagger UI renderer for CurLi."""

from typing import Any

from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse

# Minimal inline SVG monogram favicon (no external asset dependencies).
_FAVICON_URL = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect width='64' height='64' rx='14' fill='%2316110e'/%3E"
    "%3Ctext x='50%25' y='54%25' dominant-baseline='middle' text-anchor='middle' "
    "fill='%23d99b52' font-family='system-ui,sans-serif' "
    "font-weight='700' font-size='34'%3EC%3C/text%3E"
    "%3C/svg%3E"
)

_THEME_CSS = """
<style>
  :root {
    --espresso-bg: #140f0c;
    --roast-surface: #1d1612;
    --roast-elevated: #261d17;
    --roast-border: #362921;
    --cream-text: #f3e9dc;
    --latte-muted: #b8a594;
    --crema-accent: #d99b52;
    --crema-bright: #eab87c;
    --matcha-get: #74b286;
    --roast-code: #0f0b09;
  }

  html, body {
    margin: 0;
    padding: 0;
    background: var(--espresso-bg);
    color: var(--cream-text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    min-height: 100vh;
  }

  /* Hide default Swagger UI topbar for a cleaner canvas */
  .swagger-ui .topbar {
    display: none;
  }

  .swagger-ui .wrapper {
    max-width: 1120px;
    padding: 0 24px;
  }

  /* Typography */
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
    margin: 36px 0 20px;
  }
  .swagger-ui .info .title {
    font-size: 30px;
    font-weight: 700;
    letter-spacing: -0.3px;
  }
  .swagger-ui .info .title small {
    background: var(--roast-elevated);
    color: var(--crema-bright);
    border: 1px solid var(--roast-border);
    border-radius: 999px;
    padding: 2px 10px;
    vertical-align: middle;
  }
  .swagger-ui .info .title small pre {
    color: var(--crema-bright);
    font-weight: 600;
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
    border-radius: 4px;
    padding: 1px 6px;
  }

  /* Scheme container */
  .swagger-ui .scheme-container {
    background: transparent;
    box-shadow: none;
    padding: 4px 0;
  }

  /* Tag headers */
  .swagger-ui .opblock-tag {
    border-bottom: 1px solid var(--roast-border);
    padding: 10px 0;
    margin-bottom: 12px;
  }
  .swagger-ui .opblock-tag:hover {
    background: transparent;
  }

  /* Endpoint cards */
  .swagger-ui .opblock {
    background: var(--roast-surface);
    border-radius: 10px;
    border: 1px solid var(--roast-border);
    box-shadow: none;
    overflow: hidden;
    margin-bottom: 14px;
  }
  .swagger-ui .opblock.opblock-post {
    background: rgba(217, 155, 82, 0.05);
    border-color: rgba(217, 155, 82, 0.35);
  }
  .swagger-ui .opblock.opblock-post .opblock-summary-method {
    background: var(--crema-accent);
    color: var(--espresso-bg);
    border-radius: 6px;
    font-weight: 700;
  }
  .swagger-ui .opblock.opblock-get {
    background: rgba(116, 178, 134, 0.05);
    border-color: rgba(116, 178, 134, 0.35);
  }
  .swagger-ui .opblock.opblock-get .opblock-summary-method {
    background: var(--matcha-get);
    color: var(--espresso-bg);
    border-radius: 6px;
    font-weight: 700;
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
    border-radius: 6px;
  }
  .swagger-ui input[type="text"]:focus,
  .swagger-ui textarea:focus,
  .swagger-ui select:focus {
    outline: none;
    border-color: var(--crema-accent);
  }

  /* Buttons */
  .swagger-ui .btn {
    border-radius: 6px;
    box-shadow: none;
    font-weight: 600;
  }
  .swagger-ui .btn.execute {
    background: var(--crema-accent);
    border-color: var(--crema-accent);
    color: var(--espresso-bg);
    font-weight: 700;
  }
  .swagger-ui .btn.execute:hover {
    background: var(--crema-bright);
    border-color: var(--crema-bright);
  }
  .swagger-ui .btn.cancel,
  .swagger-ui .try-out__btn {
    border-color: var(--roast-border);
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
    border-radius: 6px;
  }
  .swagger-ui .model-box,
  .swagger-ui .responses-inner h4,
  .swagger-ui .responses-inner h5 {
    color: var(--cream-text);
  }
  .swagger-ui .model-box {
    background: var(--roast-surface);
    border-radius: 6px;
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
    """Render FastAPI's Swagger UI with a minimalist caffeine-inspired dark theme."""
    response = get_swagger_ui_html(
        openapi_url=openapi_url,
        title=title,
        swagger_favicon_url=_FAVICON_URL,
        swagger_ui_parameters=swagger_ui_parameters,
    )
    html = bytes(response.body).decode("utf-8")
    html = html.replace("</head>", f"{_THEME_CSS}\n</head>", 1)
    return HTMLResponse(content=html, status_code=response.status_code)
