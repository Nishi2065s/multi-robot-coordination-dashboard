import streamlit as st
import pandas as pd
import random
from streamlit_autorefresh import st_autorefresh

# ------------------ AUTO REFRESH ------------------
st.title("🤖 Multi‑Robot Coordination Dashboard")
st_autorefresh(interval=1500, key="refresh")

GRID_SIZE = 10
BLOCKED_ZONES = [(3,3), (3,4), (4,3), (6,6), (7,6)]

# ------------------ TASK ------------------
class Task:
    def __init__(self):
        self.priority = random.choices(
            ["High", "Medium", "Low"], weights=[0.3, 0.4, 0.3]
        )[0]
        self.target = (random.randint(0,9), random.randint(0,9))

# ------------------ ROBOT ------------------
class Robot:
    def __init__(self, rid):
        self.id = rid
        self.x = random.randint(0,9)
        self.y = random.randint(0,9)
        self.battery = random.randint(60,100)
        self.status = "Idle"
        self.failed = False
        self.completed_tasks = 0
        self.task = None
        self.utilization = {"Working":0,"Idle":0,"Charging":0,"FAILED":0}

    def assign_task(self, task):
        if not self.failed:
            self.task = task
            self.status = "Working"

    def move_step(self):
        if not self.task:
            return

        tx, ty = self.task.target
        nx, ny = self.x, self.y

        if self.x < tx: nx += 1
        elif self.x > tx: nx -= 1
        elif self.y < ty: ny += 1
        elif self.y > ty: ny -= 1

        if (nx, ny) not in BLOCKED_ZONES:
            self.x, self.y = nx, ny

        if (self.x, self.y) == self.task.target:
            self.completed_tasks += 1
            self.task = None
            self.status = "Idle"

    def step(self):
        if not self.failed and random.random() < 0.04:
            self.failed = True
            self.status = "FAILED"

        self.utilization[self.status] += 1
        if self.failed:
            return

        if self.status == "Working":
            self.battery -= 5
            self.move_step()
            if self.battery <= 20:
                self.status = "Charging"

        elif self.status == "Charging":
            self.battery += 10
            if self.battery >= 80:
                self.status = "Idle"

        self.battery = max(0, min(100, self.battery))

# ------------------ SESSION STATE ------------------
if "robots" not in st.session_state:
    st.session_state.robots = [Robot(i) for i in range(1,6)]
    st.session_state.priority_count = {"High":0,"Medium":0,"Low":0}

# ------------------ COORDINATOR ------------------
tasks = [Task() for _ in range(3)]
priority_order = {"High":1,"Medium":2,"Low":3}
tasks.sort(key=lambda t: priority_order[t.priority])

idle = [r for r in st.session_state.robots if r.status=="Idle" and not r.failed]
for r,t in zip(idle, tasks):
    r.assign_task(t)
    st.session_state.priority_count[t.priority]+=1

for r in st.session_state.robots:
    r.step()

# ------------------ ROBOT TABLE ------------------
st.subheader("📋 Robot Status")
robot_df = pd.DataFrame([{
    "Robot": r.id,
    "Pos": f"({r.x},{r.y})",
    "Battery": r.battery,
    "Status": r.status,
    "Tasks": r.completed_tasks
} for r in st.session_state.robots])
st.dataframe(robot_df)

# ------------------ MAP VISUAL ------------------
st.subheader("🗺️ Environment Map")

grid = [["" for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
for x,y in BLOCKED_ZONES:
    grid[y][x] = "⬛"

for r in st.session_state.robots:
    grid[r.y][r.x] = "🤖"

map_df = pd.DataFrame(grid)
st.dataframe(map_df)

# ------------------ PRIORITY GRAPH ------------------
st.subheader("🚦 Task Priority Distribution")
st.bar_chart(pd.DataFrame.from_dict(
    st.session_state.priority_count, orient="index", columns=["Tasks"]
))

# ------------------ UTILIZATION GRAPH ------------------
st.subheader("📈 Robot Utilization")
util = {}
for r in st.session_state.robots:
    for k,v in r.utilization.items():
        util[k] = util.get(k,0)+v
st.bar_chart(pd.DataFrame.from_dict(util, orient="index", columns=["Time"]))

# ------------------ KPI ------------------
st.subheader("📊 Key Metrics")
c1,c2,c3 = st.columns(3)
c1.metric("Total Tasks", sum(r.completed_tasks for r in st.session_state.robots))
c2.metric("Active Robots", sum(not r.failed for r in st.session_state.robots))
c3.metric("Failed Robots", sum(r.failed for r in st.session_state.robots))
