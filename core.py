"""Data, machine learning and safety rules for HealthGuard."""
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

COLS = ["heart_rate", "spo2", "steps", "sleep_hours"]
LIMITS = {"heart_rate": (30, 230), "spo2": (50, 100),
          "steps": (0, 5000), "sleep_hours": (0, 16)}


def sample_data(n=600, seed=42):
    """Made-up resting and light-activity readings for the demo."""
    r = np.random.default_rng(seed)
    steps = r.poisson(40, n)
    return pd.DataFrame({
        "time": pd.date_range(end=pd.Timestamp.now(), periods=n, freq="h"),
        "heart_rate": (r.normal(72, 6, n) + steps * 0.15).round(),
        "spo2": r.normal(97.5, 0.8, n).clip(94, 100).round(),
        "steps": steps,
        "sleep_hours": r.normal(7, 0.8, n).clip(4, 10).round(1),
    })


def validate(df):
    """Keep only complete, physically plausible rows."""
    df = df.copy()
    for col, (lo, hi) in LIMITS.items():
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df = df[df[col].between(lo, hi)]
    df["time"] = pd.to_datetime(df["time"], errors="coerce")
    return df.dropna(subset=["time"]).sort_values("time")


def train(df):
    """Learn what is usual for this person."""
    return IsolationForest(n_estimators=200, contamination=0.02,
                           random_state=42).fit(df[COLS])


def assess(model, reading):
    """Return (level, reasons). Fixed rules come first; ML only adds caution."""
    hr, spo2, steps = reading["heart_rate"], reading["spo2"], reading["steps"]
    urgent = []
    if spo2 < 92:
        urgent.append(f"Low blood oxygen ({spo2:.0f}%)")
    if hr > 120 and steps < 100:
        urgent.append(f"High heart rate while resting ({hr:.0f} bpm)")
    if hr < 45:
        urgent.append(f"Very low heart rate ({hr:.0f} bpm)")
    if urgent:
        return "urgent", urgent
    if model.predict(pd.DataFrame([reading])[COLS])[0] == -1:
        return "unusual", ["This differs from your usual pattern"]
    return "normal", []


def insights(df):
    """Compare the last 7 days with the time before."""
    cut = df["time"].max() - pd.Timedelta(days=7)
    new, old = df[df["time"] > cut], df[df["time"] <= cut]
    if len(new) < 2 or len(old) < 2:
        return ["Not enough history yet to compare weeks."]
    out = []
    for col, name in [("heart_rate", "Heart rate"), ("sleep_hours", "Sleep")]:
        diff = new[col].mean() - old[col].mean()
        out.append(f"{name}: {new[col].mean():.1f} on average this week "
                   f"({diff:+.1f} compared with before).")
    steadier = new["sleep_hours"].std() < old["sleep_hours"].std()
    out.append(f"Your sleep was {'more' if steadier else 'less'} consistent this week.")
    return out


RED_FLAGS = ["chest pain", "can't breathe", "cannot breathe", "breathless",
             "faint", "unconscious", "stroke", "seizure", "heavy bleeding",
             "suicid"]
TIPS = {
    "fever": "Rest, drink fluids and check your temperature. See a doctor if it is very high or lasts over 2 days.",
    "headache": "Rest, drink water and take a screen break. A sudden severe headache needs emergency care.",
    "cold": "Rest and drink warm fluids. See a doctor if breathing gets hard.",
}


def guidance(question):
    q = question.lower().replace("’", "'")
    if any(w in q for w in RED_FLAGS):
        return "This may be an emergency. Call 112 or get to a hospital now."
    for word, tip in TIPS.items():
        if word in q:
            return tip
    return "I don't have reliable advice for this. Please ask a doctor or pharmacist."
