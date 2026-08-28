import os

# Force TensorFlow to use CPU
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"

# Reduce TensorFlow log messages
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

from flask import Flask, render_template, request, jsonify

import re
import pickle
import contractions
import nltk

from bs4 import BeautifulSoup
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences


# --------------------------------------------------
# Flask Application
# --------------------------------------------------

app = Flask(__name__)
@app.errorhandler(Exception)
def handle_exception(error):

    print("ERROR:", error)

    return jsonify({
        "error": str(error)
    }), 500



# --------------------------------------------------
# Download NLTK Resources
# --------------------------------------------------

nltk.download("punkt")
nltk.download("punkt_tab")
nltk.download("stopwords")
nltk.download("wordnet")
nltk.download("omw-1.4")


# --------------------------------------------------
# Load Trained Model
# --------------------------------------------------

model = load_model("model/sentiment_lstm.keras")


# --------------------------------------------------
# Load Tokenizer
# --------------------------------------------------

with open("model/tokenizer.pkl", "rb") as file:
    tokenizer = pickle.load(file)


# --------------------------------------------------
# Load Configuration
# --------------------------------------------------

with open("model/config.pkl", "rb") as file:
    config = pickle.load(file)


MAX_LENGTH = config["max_length"]


# --------------------------------------------------
# Stopwords
# --------------------------------------------------

stop_words = set(stopwords.words("english"))

# Keep sentiment-important words
important_words = {
    "not",
    "no",
    "never",
    "nor",
    "neither"
}

stop_words = stop_words - important_words


# --------------------------------------------------
# Lemmatizer
# --------------------------------------------------

lemmatizer = WordNetLemmatizer()


# --------------------------------------------------
# NLP PREPROCESSING
# --------------------------------------------------

def preprocess_text(text):

    # 1. HTML Removal
    soup = BeautifulSoup(text, "html.parser")
    text = soup.get_text()

    # 2. Lowercasing
    text = text.lower()

    # 3. Contraction Handling
    text = contractions.fix(text)

    # 4. Cleaning
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    text = text.strip()

    # 5. Tokenization
    tokens = word_tokenize(text)

    # 6. Selective Stopword Removal
    tokens = [
        word for word in tokens
        if word not in stop_words
    ]

    # 7. Lemmatization
    tokens = [
        lemmatizer.lemmatize(word)
        for word in tokens
    ]

    # Convert tokens back into text
    return " ".join(tokens)


# --------------------------------------------------
# Home Page
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------------------------
# Prediction API
# --------------------------------------------------

@app.route("/predict", methods=["POST"])
def predict():

    try:

        data = request.get_json(silent=True)

        if not data:
            return jsonify({
                "error": "Invalid JSON request."
            }), 400

        review = data.get("review", "").strip()

        # Check empty input
        if not review:
            return jsonify({
                "error": "Please enter a movie review."
            }), 400

        print("Received review:", review)

        # ----------------------------------------------
        # Same preprocessing used during training
        # ----------------------------------------------

        clean_review = preprocess_text(review)

        print("Clean review:", clean_review)

        # ----------------------------------------------
        # Same tokenizer used during training
        # ----------------------------------------------

        sequence = tokenizer.texts_to_sequences(
            [clean_review]
        )

        # ----------------------------------------------
        # Same padding used during training
        # ----------------------------------------------

        padded_sequence = pad_sequences(
            sequence,
            maxlen=MAX_LENGTH,
            padding="post",
            truncating="post"
        )

        # ----------------------------------------------
        # LSTM Prediction
        # ----------------------------------------------

        probability = model.predict(
            padded_sequence,
            verbose=0
        )[0][0]

        probability = float(probability)

        print("Probability:", probability)

        # ----------------------------------------------
        # Sentiment
        # ----------------------------------------------

        if probability >= 0.5:

            sentiment = "Positive"
            confidence = probability * 100

        else:

            sentiment = "Negative"
            confidence = (1 - probability) * 100

        # ----------------------------------------------
        # Return Result
        # ----------------------------------------------

        return jsonify({
            "sentiment": sentiment,
            "confidence": round(confidence, 2)
        })

    except Exception as error:

        print("Prediction Error:", error)

        return jsonify({
            "error": str(error)
        }), 500


# --------------------------------------------------
# Run Flask Application
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)