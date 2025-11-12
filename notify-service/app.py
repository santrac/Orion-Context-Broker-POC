from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/notify", methods=["POST"])
def notify():
    data = request.get_json()
    print("Nueva actualización de contexto recibida:")
    print(data)
    return jsonify({"status": "ok"})

@app.route("/", methods=["GET"])
def health():
    return jsonify({"message": "Notify-Service operativo"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
