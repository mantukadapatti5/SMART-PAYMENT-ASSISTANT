async function postJson(path, body) {
  const res = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return res.json();
}

document.getElementById("detect-btn").addEventListener("click", async () => {
  const val = document.getElementById("tx-input").value;
  let data;
  try {
    data = JSON.parse(val);
    if (!Array.isArray(data)) throw new Error("Expected an array of transactions");
  } catch (e) {
    document.getElementById("detect-output").textContent = "Invalid JSON: " + e.message;
    return;
  }
  const out = await postJson('/detect_recurring', { transactions: data });
  document.getElementById("detect-output").textContent = JSON.stringify(out, null, 2);
});

document.getElementById("pay-btn").addEventListener("click", async () => {
  const id = document.getElementById("pay-id").value.trim();
  if (!id) return (document.getElementById("pay-output").textContent = "Enter transaction id");
  const out = await postJson('/one_click_pay', { transaction_id: id });
  document.getElementById("pay-output").textContent = JSON.stringify(out, null, 2);
});

document.getElementById("analysis-btn").addEventListener("click", async () => {
  const user = document.getElementById("user-id").value.trim();
  if (!user) return (document.getElementById("analysis-output").textContent = "Enter user id");
  const out = await postJson('/spend_analysis', { user_id: user });
  document.getElementById("analysis-output").textContent = JSON.stringify(out, null, 2);
});

document.getElementById("recs-btn").addEventListener("click", async () => {
  const user = document.getElementById("user-id").value.trim();
  if (!user) return (document.getElementById("analysis-output").textContent = "Enter user id");
  const out = await postJson('/recommendations', { user_id: user });
  document.getElementById("analysis-output").textContent = JSON.stringify(out, null, 2);
});