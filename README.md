# SpeedFacts — AI study guides

Turn a topic or source notes into a structured study guide using Gemini. Review the headings and bullet points in your browser, then use **Download as PDF**. The PDF uses the displayed guide, not a second model request. If the optional PDF libraries are unavailable, the browser print dialog offers **Save as PDF**.

## Run locally

Use Python 3.10 or newer:

```sh
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\\Scripts\\activate
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. For real generation, set **GEMINI_API_KEY** and **GEMINI_MODEL** (a text-generation model enabled on your account) in the process environment or a local untracked `.env` file before starting the server. These belong on the server only. Generating sends the submitted topic/notes to Google and is subject to that provider’s terms, quotas, and charges. The page itself can start without a key and will show a setup error instead of a fabricated guide.

## Serverless entry point

The existing Vercel configuration serves `public/` and `api/index.py:app`. Configure the same two environment variables in the deployment's private settings. No deployment is required for local use.

## Checks

```sh
python -m unittest discover -s tests -v
```

The tests inject a fixed response instead of contacting Gemini. A successful mock test is not a live provider check.

Optional browser acceptance: install Playwright and its Chromium plus the `pdfinfo` utility, then run `python tests/browser_smoke.py`. `CHROMIUM_BIN` and `APP_PYTHON` can point to an existing Chromium executable and app virtualenv Python. This test loads the two public PDF-library assets, generates two synthetic guides, and inspects the downloaded PDF page count; it never calls Gemini.
