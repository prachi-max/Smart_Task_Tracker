const baseUrl = "http://127.0.0.1:8000";
let token = "";

async function login() {
  const email = document.getElementById("email").value;
  const password = document.getElementById("password").value;

  // Register or login
  const register = await fetch(`${baseUrl}/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username: email.split("@")[0], email, password }),
  });

  if (!register.ok) {
    await fetch(`${baseUrl}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: email.split("@")[0], email, password }),
    })
      .then((res) => res.json())
      .then((data) => (token = data.access_token));
  } else {
    const data = await register.json();
    alert(`Registered as ${data.username}. Now login again.`);
  }
}

async function fetchTasks() {
  const res = await fetch(`${baseUrl}/tasks/`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  const tasks = await res.json();

  const list = document.getElementById("taskList");
  list.innerHTML = "";

  tasks.forEach((task) => {
    const li = document.createElement("li");
    li.innerHTML = `
      <span class="${task.is_completed ? "completed" : ""}">${task.title}</span>
      <div>
        <button onclick="toggleTask(${task.id}, ${!task.is_completed})">✔</button>
        <button onclick="deleteTask(${task.id})">❌</button>
      </div>`;
    list.appendChild(li);
  });
}

async function addTask() {
  const title = document.getElementById("title").value.trim();
  if (!title || !token) return;

  await fetch(`${baseUrl}/tasks/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ title }),
  });
  document.getElementById("title").value = "";
  fetchTasks();
}

async function toggleTask(id, is_completed) {
  await fetch(`${baseUrl}/tasks/${id}`, {
    method: "PUT",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ is_completed }),
  });
  fetchTasks();
}

async function deleteTask(id) {
  await fetch(`${baseUrl}/tasks/${id}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
  });
  fetchTasks();
}
