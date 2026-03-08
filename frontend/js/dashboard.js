const API = "http://127.0.0.1:8000";

const userId = localStorage.getItem("user_id");
const username = localStorage.getItem("username");
let currentCsvId = localStorage.getItem("csv_id");

if (!userId) {
    window.location.href = "login.html";
}

document.getElementById("user").innerText = username || "User";

function goProfile() {
    window.location.href = "profile.html";
}

/* ================= UPLOAD ================= */

function uploadCSV() {
    const file = document.getElementById("csvFile").files[0];
    if (!file) return alert("Select a CSV file");

    const form = new FormData();
    form.append("file", file);

    fetch(`${API}/csv/upload?user_id=${userId}`, {
        method: "POST",
        body: form
    })
    .then(async r => {
        const d = await r.json();
        if (!r.ok) throw new Error(d.detail || "Upload failed");

        currentCsvId = d.csv_id;
        localStorage.setItem("csv_id", d.csv_id);

        document.getElementById("uploadMsg").innerText =
            `Uploaded: ${d.filename}`;

        nextRow();
    })
    .catch(e => alert(e.message));
}

/* ================= NAVIGATION ================= */

function nextRow() {
    if (!currentCsvId) return alert("Upload CSV first");

    fetch(`${API}/dashboard/next?csv_id=${currentCsvId}`, {
        method: "POST"
    })
    .then(async r => {
        const d = await r.json();
        if (!r.ok) {
            alert(d.detail || "End of CSV");
            return;
        }
        renderRow(d);
    })
    .catch(() => alert("Server error"));
}

function prevRow() {
    if (!currentCsvId) return alert("Upload CSV first");

    fetch(`${API}/dashboard/previous?csv_id=${currentCsvId}`, {
        method: "POST"
    })
    .then(async r => {
        const d = await r.json();
        if (!r.ok) {
            alert(d.detail || "Start of CSV");
            return;
        }
        renderRow(d);
    })
    .catch(() => alert("Server error"));
}

/* ================= RENDER ================= */

function renderRow(resp) {
    const d = resp.data;

    document.getElementById("rowCounter").innerText =
        `${resp.index + 1} / ${resp.total_rows}`;

    document.getElementById("sno").innerText = d.sno;
    document.getElementById("type").innerText = d.type || "-";
    document.getElementById("domain").innerText = d.domain || "-";
    document.getElementById("language").innerText = d.language || "-";

    document.getElementById("source").value = d.sourcetext || "";
    document.getElementById("given").value = d.giventranslation || "";

    document.getElementById("similarity").innerText =
        resp.result.similarity ?? "-";
    document.getElementById("result").innerText =
        resp.result.result || "Pending";

    const modelsDiv = document.getElementById("models");
    modelsDiv.innerHTML = "";

    resp.models.forEach(m => {
        const div = document.createElement("div");
        div.className = "model-box";
        div.innerText = m.translation;
        modelsDiv.appendChild(div);
    });
}

/* ================= RESULT ================= */

function setResult(value) {
    if (!currentCsvId) return;

    fetch(`${API}/result/${value}?csv_id=${currentCsvId}`, {
        method: "PUT"
    })
    .then(r => r.json())
    .then(d => {
        document.getElementById("result").innerText = d.result;
    });
}

/* ================= REPORT ================= */

function downloadReport() {
    if (!currentCsvId) return alert("Upload CSV first");
    window.location.href = `${API}/report?csv_id=${currentCsvId}`;
}

/* ================= ASK LLM ================= */
function askLLM() {
    if (!currentCsvId) return alert("Upload CSV first");

    fetch(`${API}/ask/?csv_id=${currentCsvId}`, {
        method: "POST"
    })
    .then(async r => {
        const d = await r.json();
        if (!r.ok) {
            alert(d.detail || "LLM error");
            return;
        }

        document.getElementById("llmResponse").innerText =
            d.response || "No explanation returned";
    })
    .catch(err => {
        console.error(err);
        alert("Server error");
    });
}


/* ================= AUTO LOAD =================
   On page load, if a CSV is already active resume at its current position.
   Only advance if current_index == -1 (fresh CSV). */

if (currentCsvId) {
    // Peek at current index via a dedicated fetch before deciding direction
    fetch(`${API}/dashboard/next?csv_id=${currentCsvId}`, { method: "POST" })
        .then(async r => {
            const d = await r.json();
            if (!r.ok) {
                // End of CSV or other error — show message, don't crash
                console.warn(d.detail || "Could not load row");
                return;
            }
            renderRow(d);
        })
        .catch(err => console.error("Auto-load failed:", err));
}
