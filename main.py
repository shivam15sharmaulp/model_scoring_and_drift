from pathlib import Path

from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.responses import FileResponse
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(exist_ok=True)
INDEX_REPORT = STATIC_DIR / "index.html"

app = FastAPI(title="Model Monitoring Reports")


@app.get("/health")
def health():
    return JSONResponse({"status": "ok"})


@app.get("/", response_class=HTMLResponse)
def home():
    if INDEX_REPORT.exists() and INDEX_REPORT.stat().st_size > 0:
        return FileResponse(INDEX_REPORT, media_type="text/html")

    return """
    <html>
      <head><title>Model Monitoring Reports</title></head>
      <body>
        <h1>Model Monitoring Reports</h1>
        <p>The app is running.</p>
        <p>No report files were found yet.</p>
        <p>Run <code>python main.py</code> locally to generate the Evidently reports.</p>
        <p>Browse generated files at <a href="/reports">/reports</a>.</p>
        <p>Health check: <a href="/health">/health</a></p>
      </body>
    </html>
    """


@app.get("/reports", response_class=HTMLResponse)
def report_index():
    files = sorted(
        [
            p.name
            for p in STATIC_DIR.glob("*.html")
            if p.is_file()
        ]
    )

    if not files:
        return """
        <html>
          <head><title>Model Monitoring Reports</title></head>
          <body>
            <h1>Model Monitoring Reports</h1>
            <p>The app is running.</p>
            <p>No report files were found yet.</p>
            <p>Run <code>python main.py</code> locally and deploy the generated <code>static/</code> directory.</p>
            <p>Health check: <a href="/health">/health</a></p>
          </body>
        </html>
        """

    links = "\n".join(
      f'<li><a href="/{name}">{name}</a></li>'
        for name in files
    )

    return f"""
    <html>
      <head><title>Model Monitoring Reports</title></head>
      <body>
        <h1>Model Monitoring Reports</h1>
        <p>Open the main dashboard at <a href="/">/</a></p>
        <p>Health check: <a href="/health">/health</a></p>
        <ul>
          {links}
        </ul>
      </body>
    </html>
    """


@app.get("/{report_name}", response_class=HTMLResponse)
def report_file(report_name: str):
    report_path = STATIC_DIR / report_name

    if not report_name.endswith(".html") or not report_path.is_file():
        raise HTTPException(status_code=404, detail="Report not found")

    return FileResponse(report_path, media_type="text/html")


app.mount("/reports", StaticFiles(directory=str(STATIC_DIR), html=True), name="reports")


if __name__ == "__main__":
    from generate_reports import main as generate_reports_main

    generate_reports_main()
