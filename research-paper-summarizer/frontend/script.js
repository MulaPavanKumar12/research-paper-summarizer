// Change this if your backend runs on a different host/port
const API_BASE = "http://localhost:8000";

let currentPaperId = null;

const statusEl = document.getElementById("status");
const resultsEl = document.getElementById("results");
const uploadBtn = document.getElementById("uploadBtn");
const pdfInput = document.getElementById("pdfInput");

uploadBtn.addEventListener("click", async () => {
  const file = pdfInput.files[0];
  if (!file) {
    statusEl.textContent = "Please choose a PDF file first.";
    return;
  }

  statusEl.textContent = "Uploading and indexing PDF... (this can take a bit on first run)";
  uploadBtn.disabled = true;

  try {
    const formData = new FormData();
    formData.append("file", file);

    const uploadRes = await fetch(`${API_BASE}/upload`, {
      method: "POST",
      body: formData,
    });
    if (!uploadRes.ok) throw new Error(await uploadRes.text());
    const uploadData = await uploadRes.json();
    currentPaperId = uploadData.paper_id;

    statusEl.textContent = "Analyzing paper (summary, contributions, limitations, future work)...";

    const analyzeRes = await fetch(`${API_BASE}/analyze/${currentPaperId}`);
    if (!analyzeRes.ok) throw new Error(await analyzeRes.text());
    const analyzeData = await analyzeRes.json();

    document.getElementById("tab-summary").textContent = analyzeData.summary;
    document.getElementById("tab-contributions").textContent = analyzeData.key_contributions;
    document.getElementById("tab-limitations").textContent = analyzeData.limitations;
    document.getElementById("tab-future").textContent = analyzeData.future_work;

    resultsEl.classList.remove("hidden");
    statusEl.textContent = "Done! Explore the tabs below.";
  } catch (err) {
    console.error(err);
    statusEl.textContent = "Something went wrong: " + err.message;
  } finally {
    uploadBtn.disabled = false;
  }
});

// Tab switching
document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-content").forEach((c) => c.classList.add("hidden"));
    btn.classList.add("active");
    document.getElementById(`tab-${btn.dataset.tab}`).classList.remove("hidden");
  });
});

// Quiz generation
document.getElementById("quizBtn").addEventListener("click", async () => {
  if (!currentPaperId) return;
  const quizResultEl = document.getElementById("quizResult");
  quizResultEl.textContent = "Generating quiz...";
  try {
    const res = await fetch(`${API_BASE}/quiz/${currentPaperId}`);
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    quizResultEl.textContent = data.quiz;
  } catch (err) {
    quizResultEl.textContent = "Error: " + err.message;
  }
});

// Ask a question
document.getElementById("askBtn").addEventListener("click", async () => {
  if (!currentPaperId) return;
  const question = document.getElementById("askInput").value.trim();
  const askResultEl = document.getElementById("askResult");
  if (!question) return;

  askResultEl.textContent = "Thinking...";
  try {
    const res = await fetch(`${API_BASE}/ask/${currentPaperId}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    if (!res.ok) throw new Error(await res.text());
    const data = await res.json();
    askResultEl.textContent = data.answer;
  } catch (err) {
    askResultEl.textContent = "Error: " + err.message;
  }
});
