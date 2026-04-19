// � Smart Crop Monitoring System

// 🔹 Load sensor data from Flask (Adafruit)
async function loadSensorData() {
  try {
    const res = await fetch("http://127.0.0.1:5000/get_sensor");

    if (!res.ok) {
      throw new Error("Server not responding");
    }

    const data = await res.json();

    if (data.error) {
      console.log("Sensor error:", data.error);
      showSensorResult("Unable to refresh sensor data", "warning");
      return false;
    }

    // Update sensor values with smooth animation
    updateSensorValue("temp", data.temperature);
    updateSensorValue("hum", data.humidity);
    updateSensorValue("soil", data.soil);
    showSensorResult("Sensor values refreshed", "healthy");

    return true;

  } catch (err) {
    console.log("Fetch Error:", err);
    showSensorResult("Unable to refresh sensor data", "warning");
    return false;
  }
}

// 🔹 Update sensor value with animation
function updateSensorValue(elementId, value) {
  const element = document.getElementById(elementId);
  element.classList.add("loading");

  setTimeout(() => {
    element.innerText = value;
    element.classList.remove("loading");
  }, 300);
}

// 🔹 Refresh all data
async function refreshAllData() {
  const btn = document.querySelector(".btn-refresh");
  const originalText = btn.innerHTML;

  btn.disabled = true;
  btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Refreshing...';

  await loadSensorData();

  btn.disabled = false;
  btn.innerHTML = originalText;
}

// 🔹 Check sensor-based health
async function checkSensorHealth() {
  const btn = document.querySelector(".sensor-panel .btn-analyze");
  const resultDiv = document.getElementById("sensorResult");
  const temp = document.getElementById("temp").innerText;
  const hum = document.getElementById("hum").innerText;
  const soil = document.getElementById("soil").innerText;

  if (temp === "--" || hum === "--" || soil === "--") {
    showSensorResult("Please wait for sensor data to load", "warning");
    return;
  }

  btn.disabled = true;
  const originalText = btn.innerHTML;
  btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';

  try {
    const formData = new FormData();
    formData.append("temp", temp);
    formData.append("humidity", hum);
    formData.append("soil", soil);

    const res = await fetch("http://127.0.0.1:5000/predict_sensor", {
      method: "POST",
      body: formData
    });

    const data = await res.json();

    if (data.error) {
      showSensorResult("Analysis failed - please try again", "warning");
      return;
    }

    if (data.result === "Diseased") {
      showSensorResult("Plant needs attention - check environmental conditions", "danger");
    } else {
      showSensorResult("Plant is healthy and thriving!", "healthy");
    }

  } catch (err) {
    console.log(err);
    showSensorResult("Health check failed", "warning");
  } finally {
    btn.disabled = false;
    btn.innerHTML = originalText;
  }
}

// 🔹 Analyze image
async function analyzeImage() {
  const btn = document.querySelector(".image-panel .btn-analyze");
  const resultDiv = document.getElementById("imageResult");
  const fileInput = document.getElementById("imageInput");
  const file = fileInput.files[0];

  if (!file) {
    showImageResult("Please select an image first", "warning");
    return;
  }

  btn.disabled = true;
  const originalText = btn.innerHTML;
  btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';

  try {
    const formData = new FormData();
    formData.append("image", file);
    formData.append("model", "plant");

    const res = await fetch("http://127.0.0.1:5000/predict_image", {
      method: "POST",
      body: formData
    });

    const data = await res.json();

    if (data.error) {
      showImageResult("Analysis failed: " + data.error, "warning");
      return;
    }

    if (data.result === "Diseased") {
      showImageResult(`Disease detected: ${data.disease} (${data.confidence}% confidence) - Treatment recommended`, "danger");
    } else if (data.result === "Healthy") {
      showImageResult(`Plant is healthy: ${data.disease} (${data.confidence}% confidence)`, "healthy");
    } else {
      showImageResult("Analysis uncertain - try another image", "warning");
    }

  } catch (err) {
    console.log(err);
    showImageResult("Image analysis failed", "warning");
  } finally {
    btn.disabled = false;
    btn.innerHTML = originalText;
  }
}

// 🔹 Show sensor result
function showSensorResult(message, type) {
  const resultDiv = document.getElementById("sensorResult");
  let icon = "fas fa-info-circle";

  switch(type) {
    case "healthy":
      icon = "fas fa-heart";
      break;
    case "warning":
      icon = "fas fa-exclamation-triangle";
      break;
    case "danger":
      icon = "fas fa-times-circle";
      break;
  }

  resultDiv.innerHTML = `<div class="result-content ${type}"><i class="${icon}"></i><span>${message}</span></div>`;
}

// 🔹 Show image result
function showImageResult(message, type) {
  const resultDiv = document.getElementById("imageResult");
  let icon = "fas fa-info-circle";

  switch(type) {
    case "healthy":
      icon = "fas fa-check-circle";
      break;
    case "warning":
      icon = "fas fa-exclamation-triangle";
      break;
    case "danger":
      icon = "fas fa-times-circle";
      break;
  }

  resultDiv.innerHTML = `<div class="result-content ${type}"><i class="${icon}"></i><span>${message}</span></div>`;
}

// 🔹 Handle file input change
document.getElementById("imageInput").addEventListener("change", function(e) {
  const file = e.target.files[0];
  const fileNameSpan = document.getElementById("fileName");

  if (file) {
    fileNameSpan.innerText = file.name;
    fileNameSpan.style.color = "#228b22";
  } else {
    fileNameSpan.innerText = "No file selected";
    fileNameSpan.style.color = "#666";
  }
});

// 🔹 Initialize on page load
window.onload = function () {
  loadSensorData();

  // Auto-refresh every 60 seconds
  setInterval(loadSensorData, 60000);
};


