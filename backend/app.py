import os
import traceback
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"))

from flask import Flask, request, jsonify
from flask_cors import CORS

from agent import get_agent
from response import build_response
from tools import reset_captured_outputs, get_captured_outputs

app = Flask(__name__)
CORS(app, origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")])


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/api/chat", methods=["POST"])
def chat():
    body = request.get_json(silent=True)
    if not body or "message" not in body:
        return jsonify({"error": "Missing required field: message"}), 400

    session_id = body.get("session_id")
    message = body["message"].strip()
    if not message:
        return jsonify({"error": "Message cannot be empty"}), 400

    reset_captured_outputs()

    try:
        agent = get_agent(session_id)
        result = agent.run(message)
        agent_text = result.content or ""
    except Exception:
        return jsonify({"error": "Agent error — check server logs"}), 500

    tool_results = get_captured_outputs().copy()
    response = build_response(agent_text, tool_results)
    return jsonify(response)


if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5100))
    debug = os.getenv("FLASK_ENV") == "development"
    app.run(port=port, debug=debug)
