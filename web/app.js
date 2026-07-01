const form = document.querySelector("#orderForm");
const requestOutput = document.querySelector("#requestOutput");
const responseOutput = document.querySelector("#responseOutput");
const submitButton = document.querySelector("#submitButton");
const modeLabel = document.querySelector("#modeLabel");
const priceField = document.querySelector("#priceField");
const stopPriceField = document.querySelector("#stopPriceField");

function currentOrderType() {
  return new FormData(form).get("type");
}

function updateVisibleFields() {
  const type = currentOrderType();
  priceField.style.display = type === "MARKET" ? "none" : "block";
  stopPriceField.style.display = type === "STOP" ? "block" : "none";
}

function updateMode() {
  const dryRun = form.elements.dryRun.checked;
  modeLabel.textContent = dryRun ? "Dry run" : "Live testnet";
  modeLabel.style.color = dryRun ? "#138a54" : "#9a6700";
}

function payloadFromForm() {
  const data = new FormData(form);
  return {
    symbol: data.get("symbol").trim(),
    side: data.get("side"),
    type: data.get("type"),
    quantity: data.get("quantity").trim(),
    price: data.get("price").trim(),
    stopPrice: data.get("stopPrice").trim(),
    dryRun: data.get("dryRun") === "on",
  };
}

function showJson(element, payload) {
  element.textContent = JSON.stringify(payload, null, 2);
}

form.addEventListener("change", () => {
  updateVisibleFields();
  updateMode();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = payloadFromForm();
  showJson(requestOutput, payload);
  responseOutput.className = "";
  responseOutput.textContent = "Submitting...";
  submitButton.disabled = true;

  try {
    const response = await fetch("/api/orders", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const result = await response.json();
    responseOutput.className = result.ok ? "success" : "failure";
    showJson(responseOutput, result);
  } catch (error) {
    responseOutput.className = "failure";
    showJson(responseOutput, { ok: false, error: error.message });
  } finally {
    submitButton.disabled = false;
  }
});

updateVisibleFields();
updateMode();
