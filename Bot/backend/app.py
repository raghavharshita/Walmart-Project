# === app.py ===

from flask import Flask, request, render_template, jsonify
import os
import cv2
import numpy as np
import pickle
from keras.models import load_model
from keras.preprocessing.sequence import pad_sequences

app = Flask(__name__, template_folder='templates', static_folder='static')

# === Load Models ===
cnn_model = load_model('cnn_model.h5')
encoder_model_inf = load_model('encoder_model_inf.h5')
decoder_model_inf = load_model('decoder_model_inf.h5')

# === Load Tokenizers ===
with open('user_tokenizer.pkl', 'rb') as f:
    eng_tokenizer = pickle.load(f)
with open('bot_tokenizer.pkl', 'rb') as f:
    hin_tokenizer = pickle.load(f)

reverse_hin = {v: k for k, v in hin_tokenizer.word_index.items()}

# === Constants ===
categories = ['Heart', 'Oblong', 'Oval', 'Round', 'Square']
latent_dim = 256
max_eng_len = 15
max_hin_len = 20
UPLOAD_FOLDER = os.path.join(app.static_folder, 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# === Preprocess Text ===
def clear_text(text):
    import string
    exclude = set(string.punctuation)
    text = ''.join(ch for ch in text if ch not in exclude)
    text = text.translate(str.maketrans('', '', string.digits))
    return text.strip().lower()

# === Reply Function ===
def reply(sentence):
    sentence = clear_text(sentence)
    seq = eng_tokenizer.texts_to_sequences([sentence])
    padded = pad_sequences(seq, maxlen=max_eng_len, padding='post')
    states = encoder_model_inf.predict(padded)

    target_seq = np.zeros((1, 1))
    target_seq[0, 0] = hin_tokenizer.word_index['start_']

    decoded = []
    while True:
        output, h, c = decoder_model_inf.predict([target_seq] + states)
        token_index = np.argmax(output[0, -1, :])
        word = reverse_hin.get(token_index, '')

        if word == '_end' or len(decoded) >= max_hin_len:
            break
        if word not in ['start_', '_end']:
            decoded.append(word)

        target_seq[0, 0] = token_index
        states = [h, c]

    return ' '.join(decoded)

# === Routes ===
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    user_input = request.form.get('user_input')
    if not user_input:
        return jsonify({'reply': "No input provided."})
    try:
        bot_reply = reply(user_input)
        return jsonify({'reply': bot_reply})
    except Exception as e:
        return jsonify({'reply': f"Error: {str(e)}"})

@app.route('/predict', methods=['POST'])
def predict():
    if 'image' not in request.files:
        return jsonify({'reply': "No image uploaded."})
    file = request.files['image']
    if file.filename == '':
        return jsonify({'reply': "No image selected."})

    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    img = cv2.imread(filepath)
    if img is None:
        return jsonify({'reply': "Invalid image."})

    img = cv2.resize(img, (224, 224)) / 255.0
    img = np.expand_dims(img, axis=0)

    prediction = cnn_model.predict(img)
    predicted_class = categories[np.argmax(prediction)]

    chatbot_input = f"My face shape is {predicted_class}"
    bot_reply = reply(chatbot_input)

    return jsonify({'reply': bot_reply})

if __name__ == '__main__':
    app.run(debug=True)