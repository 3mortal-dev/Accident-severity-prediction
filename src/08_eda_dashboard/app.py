"""STATS19 2025 — publication-grade EDA dashboard (Dash).

Run from the repository root::

    .venv/bin/python src/08_eda_dashboard/app.py

The app listens on port 8504 and exposes ``server`` for WSGI deployment::

    gunicorn --chdir src/08_eda_dashboard app:server

Set ``EDA_FORCE_FALLBACK=1`` to preview the embedded verified snapshot even when
the live parquet/CSV/Markdown artefacts are present.
"""

from __future__ import annotations

import os

from dash import Dash

import callbacks
import data
import layout
from theme import BASE_CSS, register_plotly_template

register_plotly_template()

INDEX_TEMPLATE = """
<!DOCTYPE html>
<html>
  <head>
    <meta charset="UTF-8"/>
    <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
    {%metas%}
    <title>{%title%}</title>
    {%favicon%}
    {%css%}
    <style>__BASE_CSS__</style>
  </head>
  <body>
    {%app_entry%}
    <footer>
      {%config%}
      {%scripts%}
      {%renderer%}
    </footer>
  </body>
</html>
"""

app = Dash(
    __name__,
    title="STATS19 2025 · EDA Dashboard",
    update_title=None,
    suppress_callback_exceptions=True,
)
app.index_string = INDEX_TEMPLATE.replace("__BASE_CSS__", BASE_CSS)
app.layout = layout.build_layout(data.DATA)
callbacks.register_callbacks(app, data.DATA)

server = app.server


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8504")),
        debug=False,
    )
