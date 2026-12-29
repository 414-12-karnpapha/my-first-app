
import streamlit as st
import json
import os
import hashlib
import secrets
import calendar
from datetime import date, datetime

# ---------------- CONFIG ----------------
st.set_page_config(
    page_title="Reminder App",
    page_icon="🌷",
    layout="wide"
)

USER_FILE = "users.json"
TASK_FILE = "tasks.json"

# ---------------- STYLE ----------------
st.markdown("""
<style>
.stApp {
    background: #fff5f8;
    color: #59465a;
}
h1 {color:#d17fa5;}
h2, h3 {color:#a66e91;}
div.stButton > button {
    background:#e9c5f5;
    color:#59465a;
    border-radius:12px;
    border:0;
}
div.stButton > button:hover {
    background:#f5cddd;
    color:#59465a;
}
[data-testid="stMetric"] {
    background:#ffffff;
    padding:15px;
    border-radius:15px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- DATA ----------------
def read_json(filename, default):
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return default
    return default

def save_json(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

users = read_json(USER_FILE, {})
all_tasks = read_json(TASK_FILE, [])

# ---------------- PASSWORD ----------------
def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    ).hex()

    return salt, hashed

def check_password(password, salt, saved_hash):
    _, hashed = hash_password(password, salt)
    return secrets.compare_digest(hashed, saved_hash)

# ---------------- SESSION ----------------
if "user" not in st.session_state:
    st.session_state.user = None

if "selected_date" not in st.session_state:
    st.session_state.selected_date = date.today()

if "month" not in st.session_state:
    st.session_state.month = date.today().month

if "year" not in st.session_state:
    st.session_state.year = date.today().year

# ---------------- LOGIN ----------------
def register():
    username = st.session_state.reg_user.strip()
    password = st.session_state.reg_pass
    group = st.session_state.reg_group

    if not username or not password:
        st.error("กรุณากรอกข้อมูลให้ครบ")
    elif len(password) < 6:
        st.error("รหัสผ่านต้องมีอย่างน้อย 6 ตัวอักษร")
    elif username in users:
        st.error("ชื่อผู้ใช้นี้มีอยู่แล้ว")
    else:
        salt, hashed = hash_password(password)

        users[username] = {
            "salt": salt,
            "password": hashed,
            "group": group
        }

        save_json(USER_FILE, users)
        st.success("สมัครสมาชิกสำเร็จ สามารถเข้าสู่ระบบได้แล้ว")

def login():
    username = st.session_state.login_user.strip()
    password = st.session_state.login_pass

    account = users.get(username)

    if account and check_password(
        password,
        account["salt"],
        account["password"]
    ):
        st.session_state.user = username
        st.rerun()
    else:
        st.error("ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง")

if not st.session_state.user:

    st.markdown("<h1 style='text-align:center'>🌷 Reminder App</h1>",
                unsafe_allow_html=True)
    st.markdown("<p style='text-align:center'>ระบบเตือนความจำ ♡</p>",
                unsafe_allow_html=True)

    login_tab, register_tab = st.tabs(
        ["🔐 เข้าสู่ระบบ", "📝 สมัครสมาชิก"]
    )

    with login_tab:
        st.subheader("ยินดีต้อนรับกลับมา")
        st.text_input("ชื่อผู้ใช้งาน", key="login_user")
        st.text_input("รหัสผ่าน", type="password", key="login_pass")
        st.button("เข้าสู่ระบบ", on_click=login, use_container_width=True)

    with register_tab:
        st.subheader("สร้างบัญชีใหม่")
        st.text_input("ตั้งชื่อผู้ใช้งาน", key="reg_user")
        st.text_input("ตั้งรหัสผ่าน", type="password", key="reg_pass")
        st.selectbox(
            "กลุ่มผู้ใช้งาน",
            ["นักเรียน", "วัยทำงาน", "แม่บ้าน", "ผู้สูงอายุ", "อื่น ๆ"],
            key="reg_group"
        )
        st.button("สมัครสมาชิก", on_click=register,
                  use_container_width=True)

    st.stop()

# ---------------- USER DATA ----------------
username = st.session_state.user
group = users[username]["group"]

my_tasks = [
    task for task in all_tasks
    if task["owner"] == username
]

def save_my_tasks():
    global all_tasks

    others = [
        task for task in all_tasks
        if task["owner"] != username
    ]

    all_tasks = others + my_tasks
    save_json(TASK_FILE, all_tasks)

# ---------------- HEADER ----------------
st.title("🌷 Reminder App")

st.write(
    f"สวัสดี {username} ♡ | กลุ่มผู้ใช้งาน: {group}"
)

if st.button("ออกจากระบบ"):
    st.session_state.user = None
    st.rerun()

st.divider()

# ---------------- MENU ----------------
menu = st.sidebar.radio(
    "🌸 เมนูหลัก",
    [
        "หน้าหลัก",
        "เพิ่มรายการเตือนความจำ",
        "ปฏิทิน",
        "จัดการรายการงาน"
    ]
)

# ---------------- DASHBOARD ----------------
if menu == "หน้าหลัก":

    st.header("🏡 ภาพรวมของฉัน")

    total = len(my_tasks)
    completed = sum(t["done"] for t in my_tasks)
    pending = total - completed

    c1, c2, c3 = st.columns(3)

    c1.metric("📋 ทั้งหมด", total)
    c2.metric("🌱 เสร็จแล้ว", completed)
    c3.metric("⏳ ค้างอยู่", pending)

    st.subheader("📌 รายการที่กำลังจะมาถึง")

    upcoming = sorted(
        [t for t in my_tasks if not t["done"]],
        key=lambda t: (t["date"], t["time"])
    )

    if upcoming:
        for task in upcoming:
            st.info(
                f"📅 {task['date']} | ⏰ {task['time']}\n\n"
                f"**{task['title']}**"
            )
    else:
        st.success("ไม่มีงานค้างอยู่ 🎉")

# ---------------- ADD TASK ----------------
elif menu == "เพิ่มรายการเตือนความจำ":

    st.header("📝 เพิ่มรายการเตือนความจำ")

    with st.form("add_task"):

        title = st.text_input("สิ่งที่ต้องทำ")

        category = st.selectbox(
            "ประเภทงาน",
            ["การเรียน", "การทำงาน", "ส่วนตัว",
             "ครอบครัว", "อื่น ๆ"]
        )

        task_date = st.date_input(
            "เลือกวันที่",
            value=date.today()
        )

        task_time = st.time_input("เลือกเวลา")

        note = st.text_area("รายละเอียดเพิ่มเติม")

        submit = st.form_submit_button("＋ บันทึกรายการ")

        if submit:
            if title.strip():

                my_tasks.append({
                    "owner": username,
                    "title": title.strip(),
                    "category": category,
                    "date": str(task_date),
                    "time": str(task_time),
                    "note": note,
                    "done": False
                })

                save_my_tasks()
                st.success("เพิ่มรายการสำเร็จ 🌷")
            else:
                st.warning("กรุณากรอกชื่อรายการ")

# ---------------- CALENDAR ----------------
elif menu == "ปฏิทิน":

    st.header("🗓️ ปฏิทินเตือนความจำ")

    col1, col2, col3 = st.columns([1, 3, 1])

    with col1:
        if st.button("◀ เดือนก่อน"):
            if st.session_state.month == 1:
                st.session_state.month = 12
                st.session_state.year -= 1
            else:
                st.session_state.month -= 1
            st.rerun()

    with col2:
        st.markdown(
            f"<h3 style='text-align:center'>"
            f"{calendar.month_name[st.session_state.month]} "
            f"{st.session_state.year + 543}"
            f"</h3>",
            unsafe_allow_html=True
        )

    with col3:
        if st.button("เดือนถัดไป ▶"):
            if st.session_state.month == 12:
                st.session_state.month = 1
                st.session_state.year += 1
            else:
                st.session_state.month += 1
            st.rerun()

    cal = calendar.monthcalendar(
        st.session_state.year,
        st.session_state.month
    )

    weekdays = ["อา.", "จ.", "อ.", "พ.", "พฤ.", "ศ.", "ส."]
    cols = st.columns(7)

    for col, day_name in zip(cols, weekdays):
        col.markdown(f"**{day_name}**")

    for week in cal:
        cols = st.columns(7)

        for col, day in zip(cols, week):

            if day == 0:
                col.write(" ")
                continue

            selected = date(
                st.session_state.year,
                st.session_state.month,
                day
            )

            day_tasks = [
                t for t in my_tasks
                if t["date"] == str(selected)
            ]

            label = str(day)

            if day_tasks:
                label += f" 🌸{len(day_tasks)}"

            if col.button(label, key=f"day_{selected}"):
                st.session_state.selected_date = selected

    st.divider()

    selected = st.session_state.selected_date

    st.subheader(
        f"📅 รายการวันที่ {selected.strftime('%d/%m/%Y')}"
    )

    selected_tasks = [
        t for t in my_tasks
        if t["date"] == str(selected)
    ]

    if selected_tasks:
        for task in sorted(selected_tasks, key=lambda t: t["time"]):
            status = "✅" if task["done"] else "⏳"
            st.write(
                f"{status} {task['time']} | {task['title']}"
            )
    else:
        st.info("ไม่มีรายการในวันนี้")

# ---------------- MANAGE TASKS ----------------
elif menu == "จัดการรายการงาน":

    st.header("📋 จัดการรายการงาน")

    filter_status = st.selectbox(
        "กรองรายการ",
        ["ทั้งหมด", "ยังไม่เสร็จ", "เสร็จแล้ว"]
    )

    for i, task in enumerate(my_tasks):

        if filter_status == "ยังไม่เสร็จ" and task["done"]:
            continue

        if filter_status == "เสร็จแล้ว" and not task["done"]:
            continue

        with st.container(border=True):

            st.subheader(task["title"])

            st.write(
                f"📅 {task['date']} | ⏰ {task['time']}"
            )

            st.caption(
                f"ประเภท: {task['category']} | "
                f"{task['note']}"
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                if st.button("✓ เสร็จแล้ว", key=f"done_{i}"):
                    my_tasks[i]["done"] = not my_tasks[i]["done"]
                    save_my_tasks()
                    st.rerun()

            with col2:
                if st.button("✏️ แก้ไข", key=f"edit_{i}"):
                    st.session_state.edit_index = i

            with col3:
                if st.button("🗑️ ลบ", key=f"delete_{i}"):
                    my_tasks.pop(i)
                    save_my_tasks()
                    st.rerun()

    if "edit_index" in st.session_state:
        i = st.session_state.edit_index

        if i < len(my_tasks):
            task = my_tasks[i]

            st.subheader("✏️ แก้ไขรายการ")

            with st.form("edit_task"):
                new_title = st.text_input(
                    "ชื่อรายการ", value=task["title"]
                )
                new_date = st.date_input(
                    "วันที่",
                    value=date.fromisoformat(task["date"])
                )
                new_time = st.time_input(
                    "เวลา",
                    value=datetime.strptime(
                        task["time"], "%H:%M:%S"
                    ).time() if len(task["time"]) == 8
                    else datetime.strptime(
                        task["time"], "%H:%M"
                    ).time()
                )
                new_note = st.text_area(
                    "รายละเอียด", value=task["note"]
                )

                update = st.form_submit_button("บันทึกการแก้ไข")

                if update:
                    if new_title.strip():
                        task["title"] = new_title.strip()
                        task["date"] = str(new_date)
                        task["time"] = str(new_time)
                        task["note"] = new_note

                        save_my_tasks()
                        del st.session_state.edit_index
                        st.success("แก้ไขสำเร็จ")
                        st.rerun()
                    else:
                        st.warning("กรุณากรอกชื่อรายการ")
                        
# ---------------- NOTIFICATION SETTINGS ----------------
import streamlit.components.v1 as components

st.header("🔔 ตั้งค่าการแจ้งเตือน")

if "notification_enabled" not in st.session_state:
    st.session_state.notification_enabled = False

if st.button("🔔 เปิดใช้งานการแจ้งเตือน"):
    st.session_state.notification_enabled = True
    st.success("เปิดระบบตรวจสอบการแจ้งเตือนแล้ว")

if st.session_state.notification_enabled:
    st.success("🟢 ระบบแจ้งเตือนกำลังทำงาน")
else:
    st.info("⚪ กรุณาเปิดใช้งานการแจ้งเตือน")

# ---------------- REMINDER SYSTEM ----------------

if "notified_tasks" not in st.session_state:
    st.session_state.notified_tasks = set()

@st.fragment(run_every="15s")
def reminder_checker():

    if not st.session_state.get("notification_enabled", False):
        return

    now = datetime.now()

    for task in all_tasks:

        if task["owner"] != st.session_state.user:
            continue

        if task["done"]:
            continue

        due = datetime.strptime(
            task["date"] + " " + task["time"],
            "%Y-%m-%d %H:%M:%S"
        ) if len(task["time"]) == 8 else datetime.strptime(
            task["date"] + " " + task["time"],
            "%Y-%m-%d %H:%M"
        )

        task_id = task["owner"] + "_" + task["title"] + "_" + task["date"] + "_" + task["time"]

        if now >= due and task_id not in st.session_state.notified_tasks:

            st.session_state.notified_tasks.add(task_id)

            st.toast(
                "🔔 ถึงเวลาแล้ว: " + task["title"],
                icon="⏰"
            )

            st.warning(
                f"🔔 แจ้งเตือน!\n\n"
                f"รายการ: {task['title']}\n\n"
                f"เวลา: {task['time']}"
            )

            # เสียงแจ้งเตือน
            components.html("""
            <script>
            try {
                const audioContext = new
                    (window.AudioContext || window.webkitAudioContext)();

                const oscillator = audioContext.createOscillator();
                const gain = audioContext.createGain();

                oscillator.connect(gain);
                gain.connect(audioContext.destination);

                oscillator.frequency.value = 880;
                gain.gain.value = 0.2;

                oscillator.start();

                setTimeout(() => {
                    oscillator.stop();
                    audioContext.close();
                }, 700);
            } catch(e) {
                console.log("Audio unavailable");
            }
            </script>
            """, height=0)

reminder_checker()

