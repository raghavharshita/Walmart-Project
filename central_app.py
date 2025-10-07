from flask import Flask, render_template, request, send_from_directory, jsonify
import os
import cv2
import numpy as np
import pickle
from keras.models import load_model
from keras.preprocessing.sequence import pad_sequences
from jinja2 import ChoiceLoader, FileSystemLoader
from ReelShop.tryon_blueprint import tryon_bp


app = Flask(__name__,
            template_folder='project/templates',
            static_folder='project/static')
app.jinja_loader = ChoiceLoader([
    FileSystemLoader('project/templates'),
    FileSystemLoader('ReelShop/templates'),
    FileSystemLoader('Bot/backend/templates')
])
app.register_blueprint(tryon_bp)
# === Set up folder paths ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BOT_BACKEND = os.path.join(BASE_DIR, 'Bot', 'backend')
UPLOAD_FOLDER = os.path.join(BOT_BACKEND, 'static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# === Load Bot Models ===
cnn_model = load_model(os.path.join(BOT_BACKEND, 'CNN_model.h5'))
encoder_model_inf = load_model(os.path.join(BOT_BACKEND, 'encoder_model_inf.h5'))
decoder_model_inf = load_model(os.path.join(BOT_BACKEND, 'decoder_model_inf.h5'))

# === Load Tokenizers ===
with open(os.path.join(BOT_BACKEND, 'user_tokenizer.pkl'), 'rb') as f:
    eng_tokenizer = pickle.load(f)
with open(os.path.join(BOT_BACKEND, 'bot_tokenizer.pkl'), 'rb') as f:
    hin_tokenizer = pickle.load(f)

reverse_hin = {v: k for k, v in hin_tokenizer.word_index.items()}
categories = ['Heart', 'Oblong', 'Oval', 'Round', 'Square']
max_eng_len, max_hin_len = 15, 20

# === Text Cleaner ===
def clear_text(text):
    import string
    exclude = set(string.punctuation)
    text = ''.join(ch for ch in text if ch not in exclude)
    text = text.translate(str.maketrans('', '', string.digits))
    return text.strip().lower()

# === Generate Reply ===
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

# === ROUTES ===

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/bot')
def bot_page():
    return render_template('bot.html')

@app.route('/reels')
def reels_page():
    return render_template('reels.html')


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

@app.route('/project/<path:filename>')
def project_static(filename):
    return send_from_directory(os.path.join(BASE_DIR, 'project'), filename)

@app.route('/assets/<path:filename>')
def reel_assets(filename):
    return send_from_directory('ReelShop/script/assets', filename)

@app.route('/reel_static/<path:filename>', endpoint='reel_static_file')
def serve_reel_static(filename):
    return send_from_directory(os.path.join(app.root_path, 'ReelShop/static'), filename)



@app.route('/bot_static/<path:filename>')
def bot_static(filename):
    return send_from_directory('Bot/backend/static', filename)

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

# === Run ===
if __name__ == '__main__':
    app.run(debug=True)
