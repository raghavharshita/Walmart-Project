const cartItems = [
  {
    id: 1,
    name: "T-shirt",
    desc: "George Men’s and Big Men’s V Neck Tee, Sizes S-3XL",
    price: 455,
    quantity: 1,
    image: "static/assets/user1.webp"
  },
  {
    id: 2,
    name: "Specs",
    desc: "Optimum Optical Signature Blue Light Filtering Readers - Specs Appeal, +1.75",
    price: 599,
    quantity: 1,
    image: "static/assets/user3.webp"
  }
];

function renderCart() {
  const cartContainer = document.getElementById("cart-container");
  cartContainer.innerHTML = "";

  if (cartItems.length === 0) {
    cartContainer.innerHTML = `
      <div class="empty-cart">
        <p>Your cart is empty</p>
      </div>
    `;
    return;
  }

  cartItems.forEach((item, index) => {
    const cartItem = document.createElement("div");
    cartItem.className = "cart-item";
    cartItem.innerHTML = `
      <img src="${item.image}" alt="${item.name}">
      <div class="cart-item-info">
        <h4>${item.name}</h4>
        <p>${item.desc || 'No description available'}</p>
        <p>₹${item.price}</p>
      </div>
      <div class="cart-actions">
        <input type="number" min="1" value="${item.quantity}" onchange="updateQuantity(${index}, this.value)">
        <button class="button remove-button" onclick="removeItem(${index})">Remove</button>
      </div>
    `;

    cartContainer.appendChild(cartItem);
  });

  updateTotal();
}

function updateQuantity(index, quantity) {
  cartItems[index].quantity = parseInt(quantity);
  updateTotal();
}

function removeItem(index) {
  cartItems.splice(index, 1);
  renderCart();
}

function updateTotal() {
  const total = cartItems.reduce((sum, item) => sum + item.price * item.quantity, 0);
  document.getElementById("cart-total").textContent = total;
}

// ✨ Add to Cart Function
function addToCart(item) {
  const index = cartItems.findIndex(c => c.name === item.name);
  if (index !== -1) {
    cartItems[index].quantity += 1;
  } else {
    cartItems.push({ ...item, quantity: 1 });
  }
  renderCart();
}

// Suggestions
const suggestions = [
  {
    name: "Mang Tika",
    price: 255,
    image: "static/assets/user2.webp",
    desc: "Traditional forehead accessory"
  },
  {
    name: "Mini Dress with Flutter Sleeves",
    price: 1050,
    image: "static/assets/user4.webp",
    desc: "Perfect for summer outings"
  },
  {
    name: "All-in-One Caddy",
    price: 150,
    image: "static/assets/user5.webp",
    desc: "Organizer with multiple compartments"
  },
  {
    name: "Bed Frame",
    price: 3999,
    image: "static/assets/user6.webp",
    desc: "Modern & sturdy design"
  },
  {
    name: "Sound Bar for TV",
    price: 1254,
    image: "static/assets/user7.webp",
    desc: "Immersive sound experience"
  },
  {
    name: "Stripe Line Tumbler",
    price: 248,
    image: "static/assets/user8.webp",
    desc: "Stylish and durable"
  },
  {
    name: "Balloons - 12 Pieces",
    price: 89,
    image: "static/assets/user9.webp",
    desc: "Perfect for parties"
  },
  {
    name: "Task Chair with padded seat",
    price: 2566,
    image: "static/assets/user10.webp",
    desc: "Ergonomic and comfortable"
  }
];

// Render suggestion cards dynamically
function renderSuggestions() {
  const container = document.getElementById("suggestion-list");
  container.innerHTML = "";

  suggestions.forEach(item => {
    const productDiv = document.createElement("div");
    productDiv.className = "product-suggestion";
    productDiv.innerHTML = `
      <img src="${item.image}" alt="${item.name}">
      <div class="product-info">
        <h5>${item.name}</h5>
        <p>₹${item.price}</p>
      </div>
    `;

    const button = document.createElement("button");
    button.className = "button add-button";
    button.textContent = "Add to Cart";
    button.addEventListener("click", () => addToCart(item));

    productDiv.appendChild(button);
    container.appendChild(productDiv);
  });
}


renderCart();
renderSuggestions();
