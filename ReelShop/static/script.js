// Handle Try Now routing
function tryNow(type, itemName) {
  console.log("Trying:", type, itemName); // Debug line

  if (!itemName) {
    alert("Missing item name!");
    return;
  }

  let url = "";
  if (type === "clothes") url = `http://localhost:5001/clothesAR?item=${itemName}`;
  else if (type === "specs") url = `http://localhost:5001/specsAR?item=${itemName}`;
  else if (type === "jewelry") url = `http://localhost:5001/jewelryAR?item=${itemName}`;

  window.location.href = url;
}


function startAR(item) {
  window.open(`/clothesAR?item=${item}`, "_blank");
}
function jewelAR(item) {
  window.open(`/jewelryAR?item=${item}`, "_blank");
}
function specsAR(item) {
  window.open(`/specsAR?item=${item}`, "_blank");
}



// Add to cart simulation
function addToCart(item) {
  alert(`${item} added to cart!`);
}

// Global audio toggle
let isMuted = true;

function toggleGlobalSound() {
  const button = document.querySelector(".sound-toggle");
  const videos = document.querySelectorAll("video");

  isMuted = !isMuted;

  videos.forEach((video) => {
    video.muted = isMuted;
  });

  button.textContent = isMuted ? "🔇" : "🔊";
}

// --- New: Bot Logic ---

// Simulated user traits (replace later with real analysis)
const userTraits = {
  face_shape: "round",
  skin_tone: "fair",
  style_pref: "traditional"
};

// Metadata for each reel (manually mapped to index of reels)
const reelTags = [
  ["round", "fair", "kurta"],      // reel1
  ["oval", "medium", "jewelry"],   // reel2
  ["square", "fair", "glasses"]    // reel3
];

// Show or hide bot popup based on match
function checkReelMatch(index) {
  const tags = reelTags[index];
  let score = 0;

  if (tags.includes(userTraits.face_shape)) score++;
  if (tags.includes(userTraits.skin_tone)) score++;
  if (tags.includes(userTraits.style_pref)) score++;

  const botPopup = document.getElementById("bot-popup");

  if (score >= 2) {
    botPopup.style.display = "block";
  } else {
    botPopup.style.display = "none";
  }
}

// --- Enhanced Scroll Logic: video play + bot check ---

const videos = document.querySelectorAll("video");
const reels = document.querySelectorAll(".reel");

document.querySelector(".reels-container").addEventListener("scroll", () => {
  reels.forEach((reel, index) => {
    const rect = reel.getBoundingClientRect();
    const inView = rect.top < window.innerHeight && rect.bottom > 0;


    const video = reel.querySelector("video");
    if (inView) {
      video.play();
      checkReelMatch(index); // Check match when reel is in view
    } else {
      video.pause();
    }
  });
});

// Bot popup chat trigger
function startBotChat() {
  // Replace with real chatbot window trigger
  alert("Starting Bot Chat... (connect to LSTM-based Flask API here)");
}
