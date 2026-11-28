from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/search", methods=["GET"])
def search():
    q = request.args.get("q", "").strip()
    if not q:
        return jsonify({"error": "Query required"}), 400
    # Simulated lookup: replace with DB query
    results = [{"id": 1, "name": f"Result for '{q}'"}]
    return jsonify({"query": q, "results": results})

if __name__ == "__main__":
    app.run(debug=True)