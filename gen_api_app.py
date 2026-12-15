import os

import ollama
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)


@app.get("/")
def index():
	return render_template("index.html")


@app.post("/api/chat")
def chat():
	payload = request.get_json(silent=True) or {}
	if not isinstance(payload, dict):
		return jsonify(error="The request body must be a JSON object."), 400
	messages = payload.get("messages")

	if not isinstance(messages, list) or not messages or len(messages) > 40:
		return jsonify(error="Send a conversation with up to 40 messages."), 400

	conversation = []
	for message in messages:
		if not isinstance(message, dict):
			return jsonify(error="Each message must include a role and content."), 400

		role = message.get("role")
		content = message.get("content")
		if not isinstance(role, str) or role not in {"user", "assistant"}:
			return jsonify(error="Messages can only have a user or assistant role."), 400
		if not isinstance(content, str) or not content.strip() or len(content) > 4000:
			return jsonify(error="Messages must contain between 1 and 4000 characters."), 400
		conversation.append({"role": role, "content": content.strip()})

	if conversation[-1]["role"] != "user":
		return jsonify(error="The latest message must be from the user."), 400

	try:
		response = ollama.chat(
			model=os.getenv("OLLAMA_MODEL", "llama3.2"),
			messages=conversation,
		)
	except Exception:
		app.logger.exception("Ollama chat failed")
		return jsonify(error="Couldn't reach the language model. Check that Ollama is running and try again."), 502

	return jsonify(result=response.get("message", {}).get("content", ""))


if __name__ == "__main__":
	app.run(debug=os.getenv("FLASK_DEBUG") == "1")