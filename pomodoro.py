import tkinter as tk
from tkinter import messagebox
import winsound
import threading
import time

class PomodoroTimer:
    WORK_MIN = 25
    SHORT_BREAK_MIN = 5
    LONG_BREAK_MIN = 15
    SESSIONS_BEFORE_LONG_BREAK = 4

    COLORS = {
        "work":    ("#E74C3C", "#C0392B"),  # red
        "break":   ("#2ECC71", "#27AE60"),  # green
        "long":    ("#3498DB", "#2980B9"),  # blue
        "paused":  ("#F39C12", "#E67E22"),  # orange
        "bg":      "#1E1E2E",
        "surface": "#2D2D44",
        "text":    "#CDD6F4",
        "muted":   "#6C7086",
    }

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("番茄钟")
        self.root.geometry("340x440")
        self.root.resizable(False, False)
        self.root.configure(bg=self.COLORS["bg"])
        self.root.attributes("-topmost", True)

        self.seconds = self.WORK_MIN * 60
        self.running = False
        self.paused = False
        self.completed = 0
        self.current_mode = "work"

        self._build_ui()
        self._update_display()

    def _build_ui(self):
        # Title
        tk.Label(
            self.root, text="POMODORO", font=("Segoe UI", 11, "bold"),
            fg=self.COLORS["muted"], bg=self.COLORS["bg"]
        ).pack(pady=(20, 5))

        self.mode_label = tk.Label(
            self.root, text="专注", font=("Segoe UI", 13),
            fg=self.COLORS["work"][0], bg=self.COLORS["bg"]
        )
        self.mode_label.pack()

        # Timer display
        self.timer_frame = tk.Frame(self.root, bg=self.COLORS["surface"], highlightthickness=0)
        self.timer_frame.pack(pady=15)

        self.timer_label = tk.Label(
            self.timer_frame, text="25:00", font=("Segoe UI", 56, "bold"),
            fg=self.COLORS["text"], bg=self.COLORS["surface"]
        )
        self.timer_label.pack(ipadx=30, ipady=20)

        # Progress bar
        self.progress_canvas = tk.Canvas(
            self.root, width=260, height=6, bg=self.COLORS["surface"],
            highlightthickness=0
        )
        self.progress_canvas.pack(pady=(0, 15))
        self.progress_bar = self.progress_canvas.create_rectangle(
            0, 0, 0, 6, fill=self.COLORS["work"][0], outline=""
        )

        # Session dots
        self.dots_frame = tk.Frame(self.root, bg=self.COLORS["bg"])
        self.dots_frame.pack(pady=(0, 15))
        self.dot_labels = []
        for _ in range(self.SESSIONS_BEFORE_LONG_BREAK):
            dot = tk.Label(self.dots_frame, text="●", font=("Segoe UI", 12),
                           fg=self.COLORS["surface"], bg=self.COLORS["bg"])
            dot.pack(side=tk.LEFT, padx=4)
            self.dot_labels.append(dot)

        # Buttons
        btn_frame = tk.Frame(self.root, bg=self.COLORS["bg"])
        btn_frame.pack()

        self.start_btn = tk.Button(
            btn_frame, text="开始", command=self.toggle_pause,
            font=("Segoe UI", 12, "bold"), width=10, height=1,
            bg=self.COLORS["work"][0], fg="white", bd=0,
            activebackground=self.COLORS["work"][1], activeforeground="white",
            cursor="hand2"
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.reset_btn = tk.Button(
            btn_frame, text="重置", command=self.reset,
            font=("Segoe UI", 12, "bold"), width=10, height=1,
            bg=self.COLORS["surface"], fg=self.COLORS["text"], bd=0,
            activebackground="#3D3D54", activeforeground=self.COLORS["text"],
            cursor="hand2"
        )
        self.reset_btn.pack(side=tk.LEFT, padx=5)

        # Mode switch buttons
        mode_frame = tk.Frame(self.root, bg=self.COLORS["bg"])
        mode_frame.pack(pady=(10, 15))

        for text, mode, color in [
            ("专注", "work", self.COLORS["work"][0]),
            ("短休", "short_break", self.COLORS["break"][0]),
            ("长休", "long_break", self.COLORS["long"][0]),
        ]:
            btn = tk.Button(
                mode_frame, text=text, font=("Segoe UI", 9),
                command=lambda m=mode: self.switch_mode(m),
                width=8, height=1, bg=self.COLORS["surface"],
                fg=color, bd=0, cursor="hand2",
                activebackground="#3D3D54", activeforeground=color
            )
            btn.pack(side=tk.LEFT, padx=4)

    def toggle_pause(self):
        if not self.running:
            self.running = True
            self.paused = False
            self.start_btn.config(text="暂停", bg=self.COLORS["paused"][0])
            self._run_timer()
        elif not self.paused:
            self.paused = True
            self.start_btn.config(text="继续", bg=self.COLORS["break"][0])
        else:
            self.paused = False
            self.start_btn.config(text="暂停", bg=self.COLORS["paused"][0])

    def switch_mode(self, mode):
        self.running = False
        self.paused = False
        self.current_mode = mode
        if mode == "work":
            self.seconds = self.WORK_MIN * 60
        elif mode == "short_break":
            self.seconds = self.SHORT_BREAK_MIN * 60
        else:
            self.seconds = self.LONG_BREAK_MIN * 60
        self._update_display()
        self._update_mode_ui()

    def reset(self):
        self.running = False
        self.paused = False
        self.seconds = self.WORK_MIN * 60
        self.current_mode = "work"
        self.completed = 0
        self._update_display()
        self._update_mode_ui()
        self._update_dots()

    def _run_timer(self):
        if not self.running or self.paused:
            return

        if self.seconds > 0:
            self.seconds -= 1
            self._update_display()
            self.root.after(1000, self._run_timer)
        else:
            self.running = False
            self._play_sound()
            self._on_complete()

    def _on_complete(self):
        if self.current_mode == "work":
            self.completed += 1
            self._update_dots()
            if self.completed % self.SESSIONS_BEFORE_LONG_BREAK == 0:
                self.switch_mode("long_break")
            else:
                self.switch_mode("short_break")
        else:
            self.switch_mode("work")

        self.root.attributes("-topmost", True)
        self.root.lift()
        self.running = True
        self.start_btn.config(text="暂停", bg=self.COLORS["paused"][0])
        self._run_timer()

    def _update_display(self):
        m, s = divmod(self.seconds, 60)
        self.timer_label.config(text=f"{m:02d}:{s:02d}")

        # Progress bar update
        total = self._total_seconds()
        pct = 1 - (self.seconds / total) if total > 0 else 0
        self.progress_canvas.coords(self.progress_bar, 0, 0, 260 * pct, 6)

        # Color
        color = self.COLORS[self._color_key()][0]
        self.progress_canvas.itemconfig(self.progress_bar, fill=color)

    def _update_mode_ui(self):
        key = self._color_key()
        color = self.COLORS[key][0]
        self.mode_label.config(text=self._mode_text(), fg=color)
        if not self.running:
            self.start_btn.config(text="开始", bg=color)

    def _update_dots(self):
        for i in range(self.SESSIONS_BEFORE_LONG_BREAK):
            if i < self.completed % self.SESSIONS_BEFORE_LONG_BREAK:
                self.dot_labels[i].config(fg=self.COLORS["work"][0])
            else:
                self.dot_labels[i].config(fg=self.COLORS["surface"])

    def _color_key(self):
        if self.current_mode == "work":
            return "work"
        elif self.current_mode == "long_break":
            return "long"
        return "break"

    def _mode_text(self):
        return {"work": "专注", "short_break": "短休", "long_break": "长休"}[self.current_mode]

    def _total_seconds(self):
        return {"work": self.WORK_MIN * 60,
                "short_break": self.SHORT_BREAK_MIN * 60,
                "long_break": self.LONG_BREAK_MIN * 60}[self.current_mode]

    def _play_sound(self):
        threading.Thread(target=self._beep, daemon=True).start()

    def _beep(self):
        for _ in range(3):
            winsound.Beep(880, 200)
            time.sleep(0.1)
        winsound.Beep(1200, 500)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    PomodoroTimer().run()
