"""Shared Flask application for local development and Vercel."""
import os
from pathlib import Path

from flask import Flask, jsonify, request

PUBLIC = Path(__file__).resolve().parents[1] / "public"
MAX_INPUT = 16000


class NotConfigured(Exception):
    """The operator has not configured a generation provider."""


def generate_guide(topic):
    key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL")
    if not key or not model:
        raise NotConfigured()
    from google import genai

    prompt = (
        "Create a factual, structured study guide for the learner's topic or notes. "
        "Use Markdown headings and bullet lists. Include definitions, examples, "
        "and review questions with short answers. Do not return HTML. "
        "Do not invent sources or imply that live information was verified.\n\n"
        "Learner's topic or notes:\n" + topic
    )
    with genai.Client(api_key=key) as client:
        result = client.models.generate_content(model=model, contents=prompt)
    return result.text


def create_app(generator=None):
    application = Flask(__name__, static_folder=str(PUBLIC), static_url_path="")
    application.config["MAX_CONTENT_LENGTH"] = 100000
    generator = generator if generator is not None else generate_guide

    @application.get("/")
    def home():
        return application.send_static_file("index.html")

    @application.errorhandler(413)
    def too_large(_err):
        return jsonify(error="Request too large."), 413

    @application.post("/api/generate_questions")
    def generate():
        body = request.get_json(silent=True)
        topic = body.get("inputText") if isinstance(body, dict) else None
        if not isinstance(topic, str) or not topic.strip() or len(topic) > MAX_INPUT:
            return jsonify(error=f"Enter a topic or notes (1–{MAX_INPUT:,} characters)."), 400
        try:
            guide = generator(topic.strip())
        except NotConfigured:
            return jsonify(error="The study-guide provider is not configured."), 503
        except Exception:
            # Never send provider diagnostics, keys, or submitted notes back in errors.
            return jsonify(error="The study-guide provider could not complete this request."), 502
        if not isinstance(guide, str) or not guide.strip():
            return jsonify(error="The provider did not return a study guide."), 502
        return jsonify(questions=guide.strip())

    return application


app = create_app()
