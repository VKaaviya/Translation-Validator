const API = "http://127.0.0.1:8000";
const user_id = localStorage.getItem("user_id");

document.getElementById("username").innerText =
    localStorage.getItem("username");
if (!user_id) {
    window.location.href = "login.html";
}

fetch(`${API}/profile/?user_id=${user_id}`)
.then(r => r.json())
.then(data => {
    const tbody = document.getElementById("rows");

 data.files.forEach((f, i) => {
    tbody.innerHTML += `
    <tr>
        <td>${i + 1}</td>
        <td>${f.filename}</td>
        <td>
            <button onclick="del(${f.id})">Delete</button>
        </td>
        <td>
            <button onclick="choose(${f.id})">Continue</button>
        </td>
    </tr>`;
})});


function del(id) {
    fetch(`${API}/profile/delete/${id}`, { method: "DELETE" })
        .then(() => location.reload());
}

function choose(csvId) {
    localStorage.setItem("csv_id", csvId);
    window.location.href = "dashboard.html";
}