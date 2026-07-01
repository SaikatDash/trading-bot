const form = document.getElementById("orderForm");
const jsStatus = document.getElementById("jsStatus");
const requestOutput = document.getElementById("requestOutput");
const responseOutput = document.getElementById("responseOutput");
const submitButton = document.getElementById("submitButton");
const priceBox = document.getElementById("priceBox");
const stopPriceBox = document.getElementById("stopPriceBox");
const priceInput = document.getElementById("price");
const stopPriceInput = document.getElementById("stopPrice");

jsStatus.textContent = "Frontend ready";
jsStatus.classList.add("ready");

function getSelected(name) {
  return new FormData(form).get(name);
}

function renderJson(target, data, className = "") {
  target.className = className;
  target.textContent = JSON.stringify(data, null, 2);
}

function getPayload() {
  const data = new FormData(form);
  return {
    symbol: String(data.get("symbol") || "").trim().toUpperCase(),
    side: data.get("side"),
    type: data.get("type"),
    quantity: String(data.get("quantity") || "").trim(),
    price: String(data.get("price") || "").trim(),
    stopPrice: String(data.get("stopPrice") || "").trim(),
    dryRun: data.get("dryRun") === "on",
  };
}

function validate(payload) {
  if (!payload.symbol) return "Symbol is required.";
  if (!payload.quantity) return "Quantity is required.";
  if (payload.type === "LIMIT" && !payload.price) return "Limit price is required.";
  if (payload.type === "STOP" && !payload.price) return "Limit price is required for Stop Limit.";
  if (payload.type === "STOP" && !payload.stopPrice) return "Stop price is required.";
  return "";
}

function updateOrderFields() {
  const type = getSelected("type");
  const needsPrice = type === "LIMIT" || type === "STOP";
  const needsStop = type === "STOP";

  priceBox.classList.toggle("hidden", !needsPrice);
  stopPriceBox.classList.toggle("hidden", !needsStop);

  if (!needsPrice) priceInput.value = "";
  if (!needsStop) stopPriceInput.value = "";
}

async function placeOrder(event) {
  event.preventDefault();

  const payload = getPayload();
  renderJson(requestOutput, payload);

  const validationMessage = validate(payload);
  if (validationMessage) {
    renderJson(responseOutput, { ok: false, error: validationMessage }, "failure");
    return;
  }

  submitButton.disabled = true;
  responseOutput.className = "";
  responseOutput.textContent = "Sending request to backend...";

  try {
    const response = await fetch("/api/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const text = await response.text();
    let result;
    try {
      result = JSON.parse(text);
    } catch {
      result = { ok: false, error: "Backend returned non-JSON response.", raw: text };
    }

    renderJson(responseOutput, result, result.ok ? "success" : "failure");
  } catch (error) {
    renderJson(
      responseOutput,
      {
        ok: false,
        error: "Could not reach backend. Start the server with: python -m bot.web",
        detail: error.message,
      },
      "failure",
    );
  } finally {
    submitButton.disabled = false;
  }
}

form.addEventListener("change", updateOrderFields);
form.addEventListener("submit", placeOrder);
updateOrderFields();
