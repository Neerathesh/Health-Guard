"""HealthGuard website. Run: python website.py  then open http://127.0.0.1:5001"""
import random

from flask import Flask, jsonify, request, send_from_directory

import agent
import core

app = Flask(__name__)
data = core.validate(core.sample_data())
model = core.train(data)
SCENARIOS = {"rest": (72, 98, 10), "walk": (105, 97, 400),
             "lowoxygen": (88, 88, 10), "racing": (145, 96, 5)}


@app.get("/api/reading")
def reading():
    hr, spo2, steps = SCENARIOS.get(request.args.get("s"), SCENARIOS["rest"])
    r = {"heart_rate": hr + random.randint(-3, 3),
         "spo2": min(100, spo2 + random.randint(-1, 1)),
         "steps": max(0, steps + random.randint(-5, 5)), "sleep_hours": 7.0}
    level, reasons = core.assess(model, r)
    agent.LATEST.update(r, level=level, reasons=reasons)
    return jsonify(**r, level=level, reasons=reasons)


@app.get("/api/model")
def model_view():
    flags = model.predict(data[core.COLS])
    points = [[int(s), int(h), int(f)] for s, h, f in
              zip(data["steps"], data["heart_rate"], flags)]
    return jsonify(points=points, insights=core.insights(data))


@app.get("/api/ask")
def ask():
    return jsonify(answer=agent.reply(request.args.get("q", "")[:300]))


# Only these three page files are served, so key.txt stays private.
@app.get("/")
def home():
    return send_from_directory(app.root_path, "index.html")


@app.get("/<any('style.css', 'script.js'):name>")
def asset(name):
    return send_from_directory(app.root_path, name)


if __name__ == "__main__":
    print("HealthGuard with SOS: open http://127.0.0.1:5001")
    app.run(host="0.0.0.0", port=5001)