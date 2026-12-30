from functools import lru_cache

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from rag_pipeline import build_research_assistant

load_dotenv()

app = Flask(__name__)


@lru_cache(maxsize=1)
def get_research_assistant():
    return build_research_assistant()


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/analyze")
def analyze():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object with a query is required"}), 400

    query = data.get("query")
    if not isinstance(query, str) or not query.strip():
        return jsonify({"error": "No query provided"}), 400

    try:
        return jsonify(get_research_assistant()(query.strip()))
    except Exception as error:
        app.logger.exception("Research analysis failed")
        return jsonify({"error": str(error)}), 500
