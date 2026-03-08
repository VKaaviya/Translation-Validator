const API = "http://127.0.0.1:8000";

function signin() {
    auth("/auth/signup");   // create account
}

function login() {
    auth("/auth/login");  // authenticate
}

function auth(url) {
    const username = getUsername();
    const password = getPassword();

    if (!username || !password) {
        show("Username and password required");
        return; 
    }

    fetch(`${API}${url}?username=${encodeURIComponent(username)}&password=${encodeURIComponent(password)}`, {
        method: "POST"
    })
    .then(async res => {
        const data = await res.json();

        if (!res.ok) {
            show(data.detail || "Authentication failed");
            return null;
        }

        return data;
    })
    .then(data => {
    if (!data) return;

    //clear old CSV from previous session
    localStorage.removeItem("csv_id");

    //save new user session
    localStorage.setItem("user_id", data.user_id);
    localStorage.setItem("username", data.username);

    window.location.href = "dashboard.html";
})

    .catch(() => {
        show("Server error. Try again.");
    });
}

function getUsername() {
    return document.getElementById("username").value.trim();
}

function getPassword() {
    return document.getElementById("password").value.trim();
}

function show(msg) {
    document.getElementById("msg").innerText = msg;
}