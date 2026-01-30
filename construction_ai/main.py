import matplotlib.pyplot as plt
import math
import random

# -----------------------------
# ROBOTS
# -----------------------------
robots = [
    {"id": 1, "x": 0, "y": 0, "task": "transport", "priority": 3, "state": "moving", "battery": 100, "failed": False},
    {"id": 2, "x": 0, "y": 2, "task": "inspection", "priority": 2, "state": "moving", "battery": 100, "failed": False},
    {"id": 3, "x": 0, "y": 4, "task": "inspection", "priority": 3, "state": "moving", "battery": 100, "failed": False},
    {"id": 4, "x": 0, "y": 6, "task": "transport", "priority": 1, "state": "moving", "battery": 100, "failed": False},
]

# -----------------------------
# ENVIRONMENT
# -----------------------------
TARGET_X = 8
SAFE_DISTANCE = 1.2

human = {"x": 5, "y": 4}
HUMAN_SAFE_RADIUS = 1.5

charging_station = {"x": 0, "y": 9}

# -----------------------------
# METRICS
# -----------------------------
tasks_completed = 0
waiting_time = 0
collisions_avoided = 0

# -----------------------------
# COORDINATOR
# -----------------------------
def coordinator(robots):
    for r in robots:
        if r["task"] == "idle" and not r["failed"]:
            r["task"] = "inspection"
            r["priority"] = 2

# -----------------------------
# VISUAL SETUP
# -----------------------------
plt.ion()
fig, ax = plt.subplots()

# -----------------------------
# SIMULATION LOOP
# -----------------------------
for step in range(20):
    ax.clear()

    # Simulate robot failure
    if step == 8:
        robots[1]["failed"] = True
        robots[1]["state"] = "failed"
        robots[1]["task"] = "idle"

    coordinator(robots)

    # Draw human & charging station
    ax.plot(human["x"], human["y"], 'ks', markersize=10)
    ax.text(human["x"], human["y"] + 0.3, "Human")

    ax.plot(charging_station["x"], charging_station["y"], 'g^', markersize=10)
    ax.text(charging_station["x"], charging_station["y"] + 0.3, "Charge")

    for i, r in enumerate(robots):
        if r["failed"]:
            ax.plot(r["x"], r["y"], 'x', color="black", markersize=10)
            ax.text(r["x"], r["y"] + 0.2, f"R{r['id']} FAILED")
            continue

        blocked = False

        # Robot collision + priority
        for j, other in enumerate(robots):
            if i != j and not other["failed"]:
                if math.dist((r["x"], r["y"]), (other["x"], other["y"])) < SAFE_DISTANCE:
                    if r["priority"] <= other["priority"]:
                        blocked = True
                        collisions_avoided += 1

        # Human safety
        if math.dist((r["x"], r["y"]), (human["x"], human["y"])) < HUMAN_SAFE_RADIUS:
            blocked = True

        # Battery logic
        if r["battery"] < 20:
            r["task"] = "charging"

        # Re-planning
        if blocked:
            r["state"] = "waiting"
            waiting_time += 1
        else:
            r["state"] = "moving"

        # Movement
        if r["state"] == "moving":
            if r["task"] == "charging":
                if r["y"] < charging_station["y"]:
                    r["y"] += 1
                else:
                    r["battery"] = 100
                    r["task"] = "idle"
            elif r["x"] < TARGET_X:
                r["x"] += 1
                r["battery"] -= 2

        if r["x"] == TARGET_X:
            tasks_completed += 1
            r["task"] = "idle"

        # Color
        color = "red" if r["task"] == "transport" else "blue" if r["task"] == "inspection" else "orange"

        ax.plot(r["x"], r["y"], 'o', color=color)
        ax.text(r["x"], r["y"] + 0.2,
                f"R{r['id']} P{r['priority']} B{r['battery']} {r['state']}")

    ax.set_xlim(0, 10)
    ax.set_ylim(-1, 10)
    ax.set_title("Winning Multi‑Robot Construction Coordination System")
    plt.pause(0.6)

plt.ioff()
plt.show()

# -----------------------------
# FINAL METRICS
# -----------------------------
print("Tasks completed:", tasks_completed)
print("Total waiting time:", waiting_time)
print("Collisions avoided:", collisions_avoided)
