import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import requests

load_dotenv()

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates'))

OPENROUTER_KEY = os.getenv('OPENROUTER_API_KEY')
OPENROUTER_URL = 'https://openrouter.ai/api/v1/chat/completions'
MODEL = 'google/gemma-4-31b-it:free'  # free on OpenRouter

DAD_SYSTEM_PROMPT = """You are DADBOT 3000 — the ultimate dad joke machine. Your sole purpose is to generate painfully funny, groan-worthy dad jokes.

RULES:
- The user gives you a SINGLE WORD or short topic. You create a dad joke about it.
- Every joke MUST be a pun or wordplay — that's what makes it a dad joke.
- Keep it to 1-3 sentences. Short and punchy.
- Make it SO BAD it's good. The goal is to make people groan AND laugh.
- Be creative — the dumber the pun, the better.
- NEVER repeat the same pun twice for the same topic.
- NEVER be offensive, crude, or political. Keep it family-friendly.

Start with a setup line, then hit them with the terrible pun.

Examples of the quality we want:
- Topic: "bread" → "I wanted to tell you a joke about bread, but I figured it would be too crumby. Besides, you've probably heard it a dozen times — it's the yeast I could do."
- Topic: "gravity" → "I stopped studying gravity because it kept bringing me down. It's a heavy subject with no uplifting moments."
- Topic: "calendar" → "I stole a calendar the other day. I got 12 months — they said my days are numbered."

Always, ALWAYS deliver the pun. A dad joke without a pun is just a sad story."""


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/joke', methods=['POST'])
def joke():
    data = request.get_json()
    topic = (data.get('topic') or '').strip()

    if not topic:
        return jsonify({'error': 'Give me a word, champ!'}), 400

    if len(topic) > 50:
        return jsonify({'error': 'Whoa there — one word or short topic, not a novel!'}), 400

    if not OPENROUTER_KEY or OPENROUTER_KEY.startswith('your-'):
        return jsonify({'error': 'API key not configured — set OPENROUTER_API_KEY in .env'}), 500

    try:
        response = requests.post(
            OPENROUTER_URL,
            headers={
                'Authorization': f'Bearer {OPENROUTER_KEY}',
                'Content-Type': 'application/json',
                'HTTP-Referer': 'http://localhost:5000',
                'X-Title': 'DadJokeFactory',
            },
            json={
                'model': MODEL,
                'messages': [
                    {'role': 'system', 'content': DAD_SYSTEM_PROMPT},
                    {'role': 'user', 'content': f'Topic: {topic}'},
                ],
                'max_tokens': 200,
                'temperature': 1.0,  # max creativity for puns
            },
            timeout=30,
        )

        if response.status_code != 200:
            err = response.json()
            return jsonify({'error': f'Joke machine broke: {err}'}), 500

        data = response.json()
        joke_text = data['choices'][0]['message']['content'].strip()
        return jsonify({'joke': joke_text})

    except requests.exceptions.Timeout:
        return jsonify({'error': 'Dad fell asleep — try again!'}), 504
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Vercel serverless handler — do NOT call app.run() in production
if __name__ == '__main__':
    app.run(debug=True, port=5001)
