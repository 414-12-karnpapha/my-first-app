
import streamlit as st
import json
import os
from datetime import date, time, datetime

# ตั้งค่าหน้าเว็บ
st.set_page_config(
    page_title="Reminder App",
    page_icon="🌷",
    layout="centered"
)

# ตกแต่งเว็บไซต์
st.markdown("""
<style>
.stApp {
    background-color: #fff4f8;
    color: #59465a;
}
h1 {
    color: #d17fa5;
    text-align: center;
}
h2, h3 {
    color: #a66e91;
}
div.stButton > button {
    background-color: #e9c5f5;
    color: #59465a;
    border-radius: 12px;
    border: none;
}
div.stButton > button:hover {
    background-color: #d9aeea;
    color: #59465a;
}
.card {
    background-color: white;
    padding: 15px;
    border-radius: 15px;
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

# ไฟล์จัดเก็บข้อมูล
FILE = "tasks.json"

def load_tasks():
    if os.path.exists(FILE):
        try:
            with open(FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []
    return []

def save_tasks():
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(st.session_state.tasks, f,
                  ensure_ascii=False, indent=4)

if "tasks" not in st.session_state:
    st.session_state.tasks = load_tasks()

if "username" not in st.session_state:
    st.session_state.username = ""

# หัวข้อเว็บไซต์
st.title("🌷 Reminder App")
st.markdown(
    "<center>ระบบเตือนความจำ ไม่พลาดทุกเรื่องสำคัญ ♡</center>",
    unsafe_allow_html=True
)

st.divider()

# 1. ระบุชื่อผู้ใช้งาน
st.header("👤 ระบุชื่อผู้ใช้งาน")

with st.form("user_form"):
    username = st.text_input(
        "ชื่อผู้ใช้งาน",
        value=st.session_state.username
    )

    group = st.selectbox(
        "กลุ่มผู้ใช้งาน",
        ["นักเรียน", "วัยทำงาน", "แม่บ้าน",
         "ผู้สูงอายุ", "อื่น ๆ"]
    )

    save_user = st.form_submit_button("บันทึกข้อมูล")

    if save_user:
        st.session_state.username = username
        st.session_state.group = group
        st.success("บันทึกข้อมูลผู้ใช้งานเรียบร้อย ♡")

if st.session_state.username:
    st.info(
        f"ผู้ใช้งาน: {st.session_state.username} "
        f"({st.session_state.get('group', 'นักเรียน')})"
    )

st.divider()

# 2. เพิ่มรายการเตือนความจำ
st.header("📝 เพิ่มรายการเตือนความจำ")

with st.form("task_form"):
    title = st.text_input("สิ่งที่ต้องทำ")
    
    category = st.selectbox(
        "ประเภทงาน",
        ["การเรียน", "การทำงาน", "ส่วนตัว",
         "ครอบครัว", "อื่น ๆ"]
    )

    task_date = st.date_input(
        "กำหนดวันที่",
        value=date.today()
    )

    task_time = st.time_input(
        "กำหนดเวลา",
        value=time(16, 0)
    )

    note = st.text_area("รายละเอียดเพิ่มเติม")

    add = st.form_submit_button("＋ เพิ่มรายการ")

    if add:
        if title.strip():
            task = {
                "title": title,
                "category": category,
                "date": str(task_date),
                "time": str(task_time),
                "note": note,
                "done": False
            }

            st.session_state.tasks.append(task)
            save_tasks()
            st.success("เพิ่มรายการสำเร็จ 🌸")
        else:
            st.warning("กรุณากรอกสิ่งที่ต้องทำ")

st.divider()

# 3. จัดการรายการงาน
st.header("📋 จัดการรายการงาน")

if not st.session_state.tasks:
    st.info("ยังไม่มีรายการเตือนความจำ")

for i, task in enumerate(st.session_state.tasks):

    with st.container(border=True):
        st.subheader(task["title"])

        st.write(
            f"📅 {task['date']} | "
            f"⏰ {task['time']}"
        )

        st.write(f"ประเภท: {task['category']}")
        
        if task["note"]:
            st.caption(task["note"])

        if task["done"]:
            st.success("เสร็จแล้ว ✓")
        else:
            st.warning("ยังไม่เสร็จ")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("เสร็จแล้ว / ยกเลิก",
                         key=f"done_{i}"):
                task["done"] = not task["done"]
                save_tasks()
                st.rerun()

        with col2:
            if st.button("ลบรายการ",
                         key=f"delete_{i}"):
                st.session_state.tasks.pop(i)
                save_tasks()
                st.rerun()

st.divider()

# 4. ปฏิทินและตารางเวลา
st.header("🗓️ ปฏิทินและตารางเวลา")

calendar_date = st.date_input(
    "เลือกวันที่ต้องการตรวจสอบ",
    value=date.today(),
    key="calendar_date"
)

day_tasks = [
    t for t in st.session_state.tasks
    if t["date"] == str(calendar_date)
]

if day_tasks:
    for task in sorted(day_tasks,
                       key=lambda x: x["time"]):
        st.write(
            f"⏰ {task['time']} - {task['title']}"
        )
else:
    st.info("ไม่มีรายการในวันที่เลือก")

st.divider()

# 5. สรุปผลการทำงาน
st.header("📊 สรุปผลการทำงาน")

total = len(st.session_state.tasks)

completed = sum(
    1 for t in st.session_state.tasks if t["done"]
)

pending = total - completed

col1, col2, col3 = st.columns(3)

col1.metric("ทั้งหมด", total)
col2.metric("เสร็จแล้ว", completed)
col3.metric("ค้างอยู่", pending)

if total > 0:
    st.progress(completed / total)

st.caption("🌷 Reminder App — จัดการทุกเรื่องสำคัญ")
