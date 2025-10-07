const chatForm = document.getElementById('chatForm');
const chatBox = document.getElementById('chat');
const messageInput = document.getElementById('message');
const imageInput = document.getElementById('imageUpload');

// Append user/bot message bubbles
function appendMessage(sender, text) {
  const msg = document.createElement('div');
  msg.className = sender === 'user' ? 'chat-bubble user' : 'chat-bubble bot';
  msg.innerText = text;
  chatBox.appendChild(msg);
  chatBox.scrollTop = chatBox.scrollHeight;
}

// Append trait to message input box
function appendTrait(trait) {
  messageInput.value += trait;
  messageInput.focus();
}

chatForm.addEventListener('submit', async (e) => {
  e.preventDefault();

  const userText = messageInput.value.trim();
  const imageFile = imageInput.files[0];

  // --- Case 1: User typed a message only ---
  if (userText && !imageFile) {
    appendMessage('user', userText);

    const formData = new FormData();
    formData.append('user_input', userText);

    try {
      const res = await fetch('/chat', {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      appendMessage('bot', data.reply);
    } catch (err) {
      appendMessage('bot', '❌ Failed to get response.');
    }

    messageInput.value = '';
  }

  // --- Case 2: User uploaded an image only ---
  else if (imageFile && !userText) {
    appendMessage('user', '📸 Uploaded an image for analysis');

    const formData = new FormData();
    formData.append('image', imageFile);

    try {
      const res = await fetch('/predict', {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      appendMessage('bot', data.reply);
    } catch (err) {
      appendMessage('bot', '❌ Failed to analyze image.');
    }

    imageInput.value = '';
  }

  // --- Case 3: User typed text AND uploaded image ---
  else if (userText && imageFile) {
    appendMessage('user', `📸 + 📝 Sent image and text: "${userText}"`);

    // Send image first
    const formImage = new FormData();
    formImage.append('image', imageFile);

    try {
      const imgRes = await fetch('/predict', {
        method: 'POST',
        body: formImage
      });
      const imgData = await imgRes.json();
      appendMessage('bot', imgData.reply);
    } catch (err) {
      appendMessage('bot', '❌ Failed to analyze image.');
    }

    // Then send the text
    const formText = new FormData();
    formText.append('user_input', userText);

    try {
      const textRes = await fetch('/chat', {
        method: 'POST',
        body: formText
      });
      const textData = await textRes.json();
      appendMessage('bot', textData.reply);
    } catch (err) {
      appendMessage('bot', '❌ Failed to get text response.');
    }

    imageInput.value = '';
    messageInput.value = '';
  }
});
