from flask import Flask, request, jsonify, render_template
import random
import re

app = Flask(__name__)

# Expanded dictionary for small words, fixes, and common mistakes
fix_words = {
    # Pronouns
    "i": "I",
    "me": "me",
    "my": "my",
    "mine": "mine",
    "you": "you",
    "he": "he",
    "she": "she",
    "we": "we",
    "they": "they",

    # Common contractions
    "dont": "don't",
    "doesnt": "doesn't",
    "wont": "won't",
    "cant": "can't",
    "isnt": "isn't",
    "arent": "aren't",
    "wasnt": "wasn't",
    "werent": "weren't",

    # Common informal → formal
    "wanna": "want to",
    "gonna": "going to",
    "gotta": "have to",
    "im": "I'm",
    "ive": "I've",
    "id": "I'd",
    "ill": "I'll",

    # Small words & articles
    "a": "a",
    "an": "an",
    "the": "the",
    "to": "to",
    "in": "in",
    "on": "on",
    "at": "at",
    "for": "for",
    "with": "with",
    "and": "and",
    "but": "but",
    "or": "or",

    # Common typos
    "luch": "lunch",
    "homeworkk": "homework",
    "veggie": "vegetable",
    "gotto": "got to",
    "catss": "cats",
}

# Helper: split sentence into meaningful chunks
def split_sentence(sentence, chunk_size=4):
    # Fix words first
    words = [fix_words.get(w.lower(), w) for w in sentence.split()]
    sentence_fixed = " ".join(words)

    # Split by conjunctions: keep them as separate chunks
    chunks = re.split(r'\b(and|but|or)\b', sentence_fixed)
    chunks = [c.strip() for c in chunks if c.strip()]

    # Further split long phrases into chunk_size words
    final_chunks = []
    for c in chunks:
        w_list = c.split()
        for i in range(0, len(w_list), chunk_size):
            final_chunks.append(" ".join(w_list[i:i+chunk_size]))
    return final_chunks

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    data = request.json
    sentence = data.get("question", "")
    num_suggestions = int(data.get("num_suggestions", 3))
    word_limit = int(data.get("word_limit", 0))

    if not sentence.strip():
        return jsonify({"answer": ["Please enter a sentence!"]})

    chunks = split_sentence(sentence)
    suggestions = []

    for _ in range(num_suggestions):
        new_chunks = chunks[:]
        if len(new_chunks) > 1:
            random.shuffle(new_chunks)  # shuffle phrases
        new_sentence = " ".join(new_chunks)
        new_sentence = new_sentence[0].upper() + new_sentence[1:]

        if word_limit > 0:
            new_sentence = " ".join(new_sentence.split()[:word_limit])

        suggestions.append(new_sentence)

    return jsonify({"answer": suggestions})

if __name__ == "__main__":
    app.run(debug=True)
