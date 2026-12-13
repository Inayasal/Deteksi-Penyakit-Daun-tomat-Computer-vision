import base64
import io
from pathlib import Path

import numpy as np
from flask import Flask, jsonify, render_template, request
from PIL import Image
from ultralytics import YOLO

BASE = Path(__file__).parent
model = YOLO(str(BASE / "best.pt"))

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    f = request.files.get("file")
    if f is None:
        return jsonify(error="Tidak ada file yang diupload"), 400

    conf = float(request.form.get("conf", 0.25))
    img = Image.open(f.stream).convert("RGB")
    r = model.predict(np.array(img), conf=conf)[0]

    plotted = Image.fromarray(r.plot()[:, :, ::-1])
    buf = io.BytesIO()
    plotted.save(buf, format="JPEG", quality=90)
    b64 = base64.b64encode(buf.getvalue()).decode()

    dets = [
        {"label": r.names[int(b.cls)], "conf": round(float(b.conf) * 100, 1)}
        for b in r.boxes
    ]
    return jsonify(image="data:image/jpeg;base64," + b64, detections=dets)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)