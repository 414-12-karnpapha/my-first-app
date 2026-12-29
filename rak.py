<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Reminder App</title>
<style>
body {
  font-family: Tahoma, sans-serif;
  background: #fff4f8;
  color: #59465a;
  margin: 0;
  padding: 20px;}

.container {
  max-width: 700px;
  margin: auto;
}

h1 {
  text-align: center;
  color: #d17fa5;
}

.card {
  background: white;
  padding: 20px;
  margin: 15px 0;
  border-radius: 20px;
  box-shadow: 0 4px 12px #e9cbd9;
}

input, select {
  width: 100%;
  padding: 12px;
  margin: 7px 0;
  border: 1px solid #e9cbd9;
  border-radius: 10px;
  box-sizing: border-box;
}

button {
  padding: 10px 15px;
  border: none;
  border-radius: 12px;
  background: #e9c5f5;
  color: #59465a;
  cursor: pointer;
  margin: 4px;
}

button:hover {
  background: #d9aeea;
}

.task {
  background: #fff0f4;
  padding: 12px;
  margin: 10px 0;
  border-radius: 12px;
}

.done {
  text-decoration: line-through;
  opacity: 0.5;
}

.stats {
  display: flex;
  justify-content: space-around;
  text-align: center;
}

.stats div {
  background: #f4eaff;
  padding: 15px;
  border-radius: 12px;
  flex: 1;
  margin: 4px;
}
</style>
</head>

<body>
<div class="container">

<h1>🌷 Reminder App</h1>
<p style="text-align:center">
ระบบเตือนความจำ ไม่พลาดทุกเรื่องสำคัญ ♡
</p>

<div class="card">
<h2>👤 ระบุชื่อผู้ใช้งาน</h2>
<input id="username" placeholder="ชื่อผู้ใช้งาน">

<select id="group">
<option>นักเรียน</option>
<option>วัยทำงาน</option>
<option>แม่บ้าน</option>
<option>ผู้สูงอายุ</option>
<option>อื่น ๆ</option>
</select>

<button onclick="saveUser()">บันทึกข้อมูล</button>
<p id="userInfo"></p>
</div>

<div class="card">
<h2>📝 เพิ่มรายการเตือนความจำ</h2>

<input id="title" placeholder="สิ่งที่ต้องทำ">

<input id="date" type="date">

<input id="time" type="time">

<button onclick="addTask()">+ เพิ่มรายการ</button>
</div>

<div class="card">
<h2>📋 จัดการรายการงาน</h2>
<div id="taskList"></div>
</div>

<div class="card">
<h2>📊 สรุปผลการทำงาน</h2>

<div class="stats">
<div>
<h2 id="total">0</h2>
ทั้งหมด
</div>

<div>
<h2 id="completed">0</h2>
เสร็จแล้ว
</div>

<div>
<h2 id="pending">0</h2>
ค้างอยู่
</div>
</div>
</div>

</div>

<script>
let tasks = JSON.parse(
  localStorage.getItem("tasks") || "[]"
);

function saveUser() {
  let name = document.getElementById("username").value;
  let group = document.getElementById("group").value;

  localStorage.setItem("username", name);
  localStorage.setItem("group", group);

  document.getElementById("userInfo").innerText =
    "ผู้ใช้งาน: " + name + " (" + group + ")";
}

function addTask() {
  let title = document.getElementById("title").value;
  let date = document.getElementById("date").value;
  let time = document.getElementById("time").value;

  if (!title || !date || !time) {
    alert("กรุณากรอกข้อมูลให้ครบ");
    return;
  }

  tasks.push({
    id: Date.now(),
    title: title,
    date: date,
    time: time,
    done: false
  });

  saveTasks();
  renderTasks();

  document.getElementById("title").value = "";
  document.getElementById("date").value = "";
  document.getElementById("time").value = "";
}

function saveTasks() {
  localStorage.setItem("tasks", JSON.stringify(tasks));
}

function renderTasks() {
  let list = document.getElementById("taskList");
  list.innerHTML = "";

  tasks.forEach((task) => {
    let item = document.createElement("div");
    item.className = "task";

    if (task.done) item.classList.add("done");

    let text = document.createElement("span");
    text.textContent =
      task.title + " | " + task.date + " " + task.time;

    let complete = document.createElement("button");
    complete.textContent = task.done ? "ยกเลิกเสร็จ" : "เสร็จแล้ว";
    complete.onclick = () => {
      task.done = !task.done;
      saveTasks();
      renderTasks();
    };

    let edit = document.createElement("button");
    edit.textContent = "แก้ไข";
    edit.onclick = () => editTask(task.id);

    let remove = document.createElement("button");
    remove.textContent = "ลบ";
    remove.onclick = () => {
      if (confirm("ต้องการลบรายการนี้หรือไม่?")) {
        tasks = tasks.filter(t => t.id !== task.id);
        saveTasks();
        renderTasks();
      }
    };

    item.append(text, document.createElement("br"),
                complete, edit, remove);
    list.appendChild(item);
  });

  document.getElementById("total").innerText = tasks.length;
  document.getElementById("completed").innerText =
    tasks.filter(t => t.done).length;
  document.getElementById("pending").innerText =
    tasks.filter(t => !t.done).length;
}

function editTask(id) {
  let task = tasks.find(t => t.id === id);
  let newTitle = prompt("แก้ไขรายการ", task.title);

  if (newTitle !== null && newTitle.trim()) {
    task.title = newTitle.trim();
    saveTasks();
    renderTasks();
  }
}

function checkReminder() {
  let now = new Date();

  tasks.forEach(task => {
    let due = new Date(task.date + "T" + task.time);

    if (!task.done &&
        Math.abs(now - due) < 15000 &&
        !task.notified) {

      alert("🔔 ถึงเวลาแล้ว: " + task.title);
      task.notified = true;
      saveTasks();
    }
  });
}

setInterval(checkReminder, 10000);

renderTasks();

</script>
</body>
</html>
