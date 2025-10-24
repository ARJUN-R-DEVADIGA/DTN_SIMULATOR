import tkinter as tk
import random
import math
import time

# -------------------------------------------------
# DTN Visual Simulator in Python (Canvas Animation)
# -------------------------------------------------

class Node:
    def __init__(self, canvas, x, y, vx, vy, node_type="relay", radius=6):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.type = node_type
        self.has_message = node_type == "source"
        self.radius = radius
        self.id = None

    def move(self, width, height, speed):
        self.x += self.vx * speed
        self.y += self.vy * speed

        # Bounce off walls
        if self.x < self.radius or self.x > width - self.radius:
            self.vx *= -1
        if self.y < self.radius or self.y > height - self.radius:
            self.vy *= -1

    def draw(self, range_radius):
        # Color scheme
        if self.type == "target":
            fill = "#4ade80" if self.has_message else "#22c55e"  # bright green / green
        elif self.type == "source":
            fill = "#38bdf8"  # blue
        elif self.has_message:
            fill = "#f97316"  # orange
        else:
            fill = "#6b7280"  # gray

        # Draw range if node has message
        if self.has_message:
            color = "#f9731640" if self.type != "target" else "#4ade8040"
            self.canvas.create_oval(
                self.x - range_radius, self.y - range_radius,
                self.x + range_radius, self.y + range_radius,
                outline=color, width=1
            )

        # Draw node
        self.canvas.create_oval(
            self.x - self.radius, self.y - self.radius,
            self.x + self.radius, self.y + self.radius,
            fill=fill, outline=""
        )


class DTNSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("🌐 DTN Visual Simulator - Python Edition")
        self.root.geometry("1000x700")
        self.root.configure(bg="#0b0c10")

        # --- Parameters ---
        self.node_count = tk.IntVar(value=50)
        self.speed = tk.DoubleVar(value=1.5)
        self.range = tk.DoubleVar(value=100)

        # --- Control Frame ---
        control_frame = tk.Frame(root, bg="#1f2833")
        control_frame.pack(fill=tk.X, padx=10, pady=10)

        def add_label(text):
            tk.Label(control_frame, text=text, bg="#1f2833", fg="#66fcf1", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=5)

        add_label("Nodes:")
        tk.Scale(control_frame, from_=10, to=200, orient=tk.HORIZONTAL, variable=self.node_count,
                 bg="#1f2833", fg="white", highlightthickness=0).pack(side=tk.LEFT)

        add_label("Speed:")
        tk.Scale(control_frame, from_=0.5, to=5, resolution=0.5, orient=tk.HORIZONTAL, variable=self.speed,
                 bg="#1f2833", fg="white", highlightthickness=0).pack(side=tk.LEFT)

        add_label("Range:")
        tk.Scale(control_frame, from_=30, to=200, orient=tk.HORIZONTAL, variable=self.range,
                 bg="#1f2833", fg="white", highlightthickness=0).pack(side=tk.LEFT)

        tk.Button(control_frame, text="▶ Start / Restart Simulation", bg="#45a29e", fg="white",
                  font=("Arial", 10, "bold"), relief="flat", command=self.start_simulation).pack(side=tk.RIGHT, padx=10)

        self.status_label = tk.Label(root, text="Press Start to begin...", bg="#0b0c10", fg="#cccccc",
                                     font=("Arial", 14, "bold"))
        self.status_label.pack(pady=5)

        # --- Canvas ---
        self.canvas = tk.Canvas(root, bg="#0b0c10", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.nodes = []
        self.running = False
        self.start_time = 0
        self.message_delivered = False

    def start_simulation(self):
        self.running = True
        self.message_delivered = False
        self.canvas.delete("all")
        self.nodes = []
        self.start_time = time.time()

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        # --- Create Source ---
        src = Node(self.canvas, 40, 40, random.uniform(-1, 1), random.uniform(-1, 1), "source")
        self.nodes.append(src)

        # --- Create Target ---
        tgt = Node(self.canvas, width - 40, height - 40, random.uniform(-1, 1), random.uniform(-1, 1), "target")
        self.nodes.append(tgt)

        # --- Create Relays ---
        for _ in range(self.node_count.get() - 2):
            x = random.randint(50, width - 50)
            y = random.randint(50, height - 50)
            vx = random.uniform(-1, 1)
            vy = random.uniform(-1, 1)
            node = Node(self.canvas, x, y, vx, vy)
            self.nodes.append(node)

        self.status_label.config(text="Simulation running... Message propagating...", fg="#facc15")
        self.animate()

    def animate(self):
        if not self.running:
            return

        self.canvas.delete("all")
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        rng = self.range.get()
        spd = self.speed.get()

        # Message propagation logic
        holders = [n for n in self.nodes if n.has_message]
        receivers = [n for n in self.nodes if not n.has_message]

        for h in holders:
            for r in receivers:
                d = math.dist((h.x, h.y), (r.x, r.y))
                if d < rng:
                    r.has_message = True
                    if r.type == "target":
                        self.message_delivered = True

        # Update and draw all nodes
        for node in self.nodes:
            node.move(width, height, spd)
            node.draw(rng)

        # Check delivery condition
        if self.message_delivered:
            elapsed = time.time() - self.start_time
            self.status_label.config(
                text=f"Message delivered successfully in {elapsed:.2f} seconds!",
                fg="#4ade80"
            )
            self.running = False
            # Final render to highlight target
            for node in self.nodes:
                node.draw(rng)
            return

        # Keep updating
        elapsed = time.time() - self.start_time
        self.status_label.config(
            text=f"Propagating... {elapsed:.1f}s",
            fg="#facc15"
        )
        self.root.after(30, self.animate)


# Run
if __name__ == "__main__":
    root = tk.Tk()
    app = DTNSimulator(root)
    root.mainloop()
