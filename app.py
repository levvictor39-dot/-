from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from story_generator import DurationError, StoryRequest, generate_story


class StoryApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("YouTube Драматические Истории")
        self.root.geometry("980x760")

        self.description_var = tk.StringVar()
        self.duration_var = tk.IntVar(value=20)

        self._build_ui()

    def _build_ui(self) -> None:
        frame = ttk.Frame(self.root, padding=14)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            frame,
            text="Описание истории (идея, персонажи, конфликт):",
            font=("Arial", 11, "bold"),
        ).pack(anchor=tk.W)

        self.input_box = tk.Text(frame, height=8, wrap=tk.WORD)
        self.input_box.pack(fill=tk.X, pady=(6, 12))

        controls = ttk.Frame(frame)
        controls.pack(fill=tk.X)

        ttk.Label(controls, text="Длительность (минут):").pack(side=tk.LEFT)
        duration_spin = ttk.Spinbox(
            controls,
            from_=20,
            to=120,
            textvariable=self.duration_var,
            width=6,
        )
        duration_spin.pack(side=tk.LEFT, padx=(8, 16))

        ttk.Button(controls, text="Сгенерировать", command=self.generate).pack(side=tk.LEFT)
        ttk.Button(controls, text="Сохранить в .txt", command=self.save_text).pack(
            side=tk.LEFT, padx=8
        )

        self.meta_label = ttk.Label(frame, text="Готово к генерации.")
        self.meta_label.pack(anchor=tk.W, pady=(10, 4))

        self.output_box = tk.Text(frame, wrap=tk.WORD)
        self.output_box.pack(fill=tk.BOTH, expand=True)

    def generate(self) -> None:
        description = self.input_box.get("1.0", tk.END).strip()
        duration = self.duration_var.get()

        try:
            result = generate_story(StoryRequest(description=description, duration_minutes=duration))
        except (ValueError, DurationError) as exc:
            messagebox.showerror("Ошибка", str(exc))
            return

        self.output_box.delete("1.0", tk.END)
        self.output_box.insert(tk.END, result.script)

        self.meta_label.config(
            text=(
                f"Сгенерировано: {result.actual_words} слов "
                f"(цель: ~{result.target_words}). Заголовок: {result.title}"
            )
        )

    def save_text(self) -> None:
        content = self.output_box.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("Пусто", "Сначала сгенерируйте историю.")
            return

        path = filedialog.asksaveasfilename(
            title="Сохранить сценарий",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")],
            initialfile="youtube_story_script.txt",
        )
        if not path:
            return

        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

        messagebox.showinfo("Готово", f"Файл сохранен:\n{path}")


def main() -> None:
    root = tk.Tk()
    StoryApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
