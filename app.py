
from flask import Flask, render_template, request, jsonify

import nltk
import string
import json
import os

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Initialize Flask
app = Flask(__name__)


# Download required NLTK data
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('punkt_tab', quiet=True)


# Text preprocessing
def preprocess_text(text):

    text = text.lower()

    text = text.translate(
        str.maketrans('', '', string.punctuation)
    )

    words = word_tokenize(text)

    stop_words = set(stopwords.words('english'))

    words = [
        word for word in words
        if word not in stop_words
    ]

    return " ".join(words)


# Load FAQ dataset
base_dir = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(base_dir, 'faqs.json'), 'r', encoding='utf-8') as file:
    faqs = json.load(file)


questions = [faq['question'] for faq in faqs]
answers = [faq['answer'] for faq in faqs]


# Preprocess FAQ questions
processed_questions = [
    preprocess_text(question)
    for question in questions
]


# TF-IDF vectorization
vectorizer = TfidfVectorizer()

faq_vectors = vectorizer.fit_transform(
    processed_questions
)


# FAQ matching function
def get_answer(user_question):

    processed_input = preprocess_text(user_question)

    if not processed_input:
        return "Please enter a valid question."

    input_vector = vectorizer.transform(
        [processed_input]
    )

    similarities = cosine_similarity(
        input_vector,
        faq_vectors
    )

    scores = similarities[0]

    best_score = scores.max()

    if best_score < 0.15:
        return "Sorry, I couldn't find a suitable answer. Please ask another question."

    candidate_indices = [
        i for i, score in enumerate(scores)
        if score == best_score
    ]

    user_words = set(processed_input.split())

    best_match_index = max(
        candidate_indices,
        key=lambda i: len(
            user_words.intersection(
                set(processed_questions[i].split())
            )
        )
    )

    return answers[best_match_index]


# Home page
@app.route('/')
def home():
    return render_template('index.html')


# Receive user question and return chatbot response
@app.route('/get_response', methods=['POST'])
def chatbot_response():

    data = request.get_json()

    user_question = data.get('message', '')

    response = get_answer(user_question)

    return jsonify({'answer': response})


# Run Flask application
if __name__ == '__main__':
    app.run(debug=True)
