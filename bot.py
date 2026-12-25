"""Small offline health bot: emergency rules first, then TF-IDF text matching."""
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SELF_HARM = r"suicid|kill myself|end my life|self.?harm|hurt myself|want to die"
EMERGENCY = (r"chest (pain|tight)|breath|faint|unconscious|stroke|slurred|face droop|seizure|"
             r"\bfits\b|heavy bleeding|bleeding (won't|not) stop|snake|poison|overdose|"
             r"chok|head injury")
AT_RISK = r"\b(baby|infant|child|kid|toddler|pregnan\w*)\b"
DOCTOR = " See a doctor if it gets worse or does not improve."

TOPICS = {
    "fever": (["i have a fever", "high temperature", "feeling feverish"],
              "Rest, drink plenty of fluids, wear light clothes and check your temperature. "
              "A very high fever, a stiff neck, confusion or fever over 2 days needs a doctor."),
    "headache": (["i have a headache", "my head hurts", "migraine"],
                 "Rest in a quiet dim room, drink water and take a screen break. "
                 "A sudden severe headache is an emergency: call 112."),
    "cold": (["i have a cold", "cough", "sore throat", "runny blocked nose"],
             "Rest, drink warm fluids and gargle with warm salt water for a sore throat."),
    "stomach": (["stomach ache", "upset stomach", "vomiting", "loose motion diarrhea", "acidity gas"],
                "Sip ORS or water often and eat light food. Blood, severe pain or being "
                "unable to keep fluids down needs a doctor today."),
    "burn": (["i burnt my hand", "burn", "hot water burn"],
             "Cool it under running water for 20 minutes and cover loosely. No ice or toothpaste. "
             "Large, deep or face burns need urgent care."),
    "cut": (["small cut", "wound bleeding", "scraped my knee"],
            "Press firmly with a clean cloth, rinse with clean water and cover it. "
            "Deep or dirty wounds need a doctor, who can check your tetanus cover."),
    "sleep": (["cannot sleep", "insomnia", "poor sleep"],
              "Keep a fixed sleep time, avoid screens and caffeine late, and keep the room dark."),
    "stress": (["feeling stressed", "anxious", "exam tension"],
               "Try slow breaths, a short walk and talking to someone you trust. "
               "Tele-MANAS (14416) offers free support."),
}

phrases = [p for examples, _ in TOPICS.values() for p in examples]
labels = [name for name, (examples, _) in TOPICS.items() for _ in examples]
vectorizer = TfidfVectorizer(stop_words="english")
matrix = vectorizer.fit_transform(phrases)


def reply(message):
    text = message.lower().replace("’", "'")
    if re.search(SELF_HARM, text):
        return ("You deserve support right now. Call Tele-MANAS on 14416, or 112 if you are "
                "in immediate danger. Please tell someone near you and ask them to stay with you.")
    if re.search(EMERGENCY, text):
        return "This may be an emergency. Call 112 or 108 now and do not wait."
    if re.search(AT_RISK, text):
        return "For a baby, child or pregnancy, please speak to a doctor. In an emergency call 112."
    scores = cosine_similarity(vectorizer.transform([text]), matrix)[0]
    best = scores.argmax()
    if scores[best] < 0.35:
        return "I don't have reliable advice for that. Please ask a doctor or pharmacist."
    return TOPICS[labels[best]][1] + DOCTOR
