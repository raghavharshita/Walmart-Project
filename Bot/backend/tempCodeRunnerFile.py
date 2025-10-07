ict', methods=['POST'])
# def predict():
#     if 'image' not in request.files:
#         return "No image uploaded", 400
#     file = request.files['image']
#     if file.filename == '':
#         return "No image selected", 400

#     filepath = os.path.join(UPLOAD_FOLDER, file.filename)
#     file.save(filepath)

#     img = cv2.imread(filepath)
#     if img is None:
#         return "Invalid image", 400

#     img = cv2.resize(img, (224, 224)) / 255.0
#     img = np.expand_dims(img, axis=0)

#     prediction = cnn_model.predict(img)
#     predicted_class = categories[np.argmax(prediction)]

#     # Instead of returning a message, send the face shape to the chatbot
#     chatbot_input = f"My face shape is {predicted_class}"
#     chatbot_response = reply(chatbot_input)

#     return jsonify({'reply': chatbot_response})

# @app.route('/chat', methods=['POST'])
# def chat():
#     user_input = request.form['user_input']
#     response = reply(user_input)
#     return jsonify({'repl