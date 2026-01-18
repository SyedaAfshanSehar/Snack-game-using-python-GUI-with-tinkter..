import tkinter as tk
import random
import math
import os

# ================= CONFIG ================= #
WIDTH, HEIGHT = 800, 560
GRID = 20
BASE_SPEED = 120
BG = "#020617"
PANEL = "#0f172a"
TEXT = "#e5e7eb"
SNAKE_BASE = (0, 255, 160)
FOOD_COLORS = ["#ff4757", "#ffa502", "#ff6b81"]
HIGH_SCORE_FILE = "snake_pro_highscore.txt"


class ProfessionalSnake:
    def __init__(self, root):
        self.root = root
        self.root.title("🐍 Professional Realistic Snake")
        self.root.resizable(False, False)

        self.score = 0
        self.level = 1
        self.speed = BASE_SPEED
        self.direction = "Right"
        self.paused = False

        self.load_high_score()
        self.build_ui()
        self.reset_game()

    # ================= UI ================= #
    def build_ui(self):
        top = tk.Frame(self.root, bg=PANEL)
        top.pack(fill="x")

        self.info = tk.Label(
            top,
            font=("Segoe UI", 14, "bold"),
            bg=PANEL,
            fg=TEXT
        )
        self.info.pack(pady=8)

        self.canvas = tk.Canvas(
            self.root,
            width=WIDTH,
            height=HEIGHT,
            bg=BG,
            highlightthickness=0
        )
        self.canvas.pack()

        bottom = tk.Frame(self.root, bg=PANEL)
        bottom.pack(fill="x", pady=6)

        tk.Button(
            bottom, text="🔁 Restart",
            font=("Segoe UI", 11),
            bg="#22c55e", fg="white",
            command=self.reset_game
        ).pack(side="left", padx=12)

        tk.Button(
            bottom, text="⏸ Pause",
            font=("Segoe UI", 11),
            bg="#3b82f6", fg="white",
            command=self.toggle_pause
        ).pack(side="right", padx=12)

        for key in ["Left", "Right", "Up", "Down"]:
            self.root.bind(f"<{key}>", lambda e, k=key: self.change_dir(k))
        self.root.bind("<space>", lambda e: self.toggle_pause())

    # ================= GAME ================= #
    def reset_game(self):
        self.canvas.delete("all")
        self.score = 0
        self.level = 1
        self.speed = BASE_SPEED
        self.direction = "Right"
        self.paused = False

        cx, cy = WIDTH // 2, HEIGHT // 2
        self.snake = [(cx - i * GRID, cy) for i in range(6)]
        self.food = self.spawn_food()
        self.animate()

    def spawn_food(self):
        while True:
            pos = (
                random.randrange(0, WIDTH, GRID),
                random.randrange(0, HEIGHT, GRID)
            )
            if pos not in self.snake:
                return (pos[0], pos[1], random.choice(FOOD_COLORS), 0)

    def animate(self):
        if self.paused:
            return

        x, y = self.snake[0]
        if self.direction == "Left": x -= GRID
        if self.direction == "Right": x += GRID
        if self.direction == "Up": y -= GRID
        if self.direction == "Down": y += GRID

        head = (x, y)

        if self.collision(head):
            self.game_over()
            return

        self.snake.insert(0, head)

        if head == self.food[:2]:
            self.score += 10
            self.speed = max(45, self.speed - 1)
            if self.score % 80 == 0:
                self.level += 1
            self.food = self.spawn_food()
        else:
            self.snake.pop()

        self.draw()
        self.root.after(self.speed, self.animate)

    def collision(self, head):
        x, y = head
        return (
            x < 0 or y < 0 or x >= WIDTH or y >= HEIGHT or
            head in self.snake[1:]
        )

    # ================= DRAW ================= #
    def draw(self):
        self.canvas.delete("all")

        # ---- FOOD (PULSE) ----
        fx, fy, color, t = self.food
        pulse = 4 * math.sin(t)
        r = GRID // 2 + pulse
        self.canvas.create_oval(
            fx + GRID//2 - r, fy + GRID//2 - r,
            fx + GRID//2 + r, fy + GRID//2 + r,
            fill=color, outline=""
        )
        self.food = (fx, fy, color, t + 0.35)

        # ---- SNAKE BODY ----
        for i, (x, y) in enumerate(self.snake):
            thickness = max(6, GRID - i)
            shade = max(80, 255 - i * 10)
            color = f"#{0:02x}{shade:02x}{140:02x}"

            self.canvas.create_oval(
                x + GRID//2 - thickness//2,
                y + GRID//2 - thickness//2,
                x + GRID//2 + thickness//2,
                y + GRID//2 + thickness//2,
                fill=color, outline=""
            )

        # ---- HEAD ----
        hx, hy = self.snake[0]
        head_r = GRID // 1.4
        self.canvas.create_oval(
            hx + GRID//2 - head_r,
            hy + GRID//2 - head_r,
            hx + GRID//2 + head_r,
            hy + GRID//2 + head_r,
            fill="#00ff99", outline=""
        )

        # ---- EYES ----
        ex, ey = GRID//4, GRID//4
        if self.direction == "Left":
            eyes = [(hx+6, hy+6), (hx+6, hy+GRID-6)]
        elif self.direction == "Right":
            eyes = [(hx+GRID-10, hy+6), (hx+GRID-10, hy+GRID-6)]
        elif self.direction == "Up":
            eyes = [(hx+6, hy+6), (hx+GRID-6, hy+6)]
        else:
            eyes = [(hx+6, hy+GRID-10), (hx+GRID-6, hy+GRID-10)]

        for ex, ey in eyes:
            self.canvas.create_oval(ex, ey, ex+4, ey+4, fill="black")

        self.info.config(
            text=f"Score: {self.score}   Level: {self.level}   High Score: {self.high_score}"
        )

    # ================= CONTROLS ================= #
    def change_dir(self, new):
        opposite = {"Left":"Right","Right":"Left","Up":"Down","Down":"Up"}
        if new != opposite.get(self.direction):
            self.direction = new

    def toggle_pause(self):
        self.paused = not self.paused
        if not self.paused:
            self.animate()

    # ================= GAME OVER ================= #
    def game_over(self):
        self.paused = True
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()

        self.canvas.create_text(
            WIDTH//2, HEIGHT//2,
            text="GAME OVER",
            font=("Segoe UI", 40, "bold"),
            fill="red"
        )

    # ================= SCORE ================= #
    def load_high_score(self):
        if os.path.exists(HIGH_SCORE_FILE):
            with open(HIGH_SCORE_FILE) as f:
                self.high_score = int(f.read())
        else:
            self.high_score = 0

    def save_high_score(self):
        with open(HIGH_SCORE_FILE, "w") as f:
            f.write(str(self.high_score))


# ================= RUN ================= #
root = tk.Tk()
ProfessionalSnake(root)
root.mainloop()
