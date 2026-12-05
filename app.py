"""Настольная игра в судоку на Tkinter."""

import sys
import time
import tkinter as tk

from sudoku import BOX_SIZE, DIFFICULTIES, PEERS, SIZE, Game, new_puzzle

PAGE = "#edf2ec"
CARD = "#ffffff"
INK = "#192f2b"
MUTED = "#506a64"
ACCENT = "#255d50"
ACCENT_HOVER = "#1b4b40"
SOFT = "#eaf3ee"
SOFT_HOVER = "#d9ebe2"
FONT = "Segoe UI"
TITLE_FONT = "Segoe UI Semibold"
INITIAL_MESSAGE = "Заполните пустые клетки цифрами от 1 до 9."


class SudokuApp:
    def __init__(self, root):
        self.root = root
        self.windowing_system = root.tk.call("tk", "windowingsystem")
        self.game = None
        self.difficulty = DIFFICULTIES[0]
        self.selected = 0
        self.started_at = time.monotonic()
        self.finished_after = None
        self.errors = frozenset()
        self.board_bounds = (0, 0, 0)
        self.message = tk.StringVar(value=INITIAL_MESSAGE)
        self.timer = tk.StringVar(value="00:00")
        self.remaining = tk.StringVar()
        self.notes_mode = tk.BooleanVar(value=False)
        self.level_buttons = {}

        root.title("Судоку")
        root.geometry("1000x720")
        root.minsize(860, 630)
        root.configure(bg=PAGE)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        page = tk.Frame(root, bg=PAGE)
        page.grid(row=0, column=0, sticky="nsew", padx=32, pady=(22, 20))
        page.columnconfigure(0, weight=1)
        page.rowconfigure(1, weight=1)
        self._build_header(page)

        content = tk.Frame(page, bg=PAGE)
        content.grid(row=1, column=0, sticky="nsew", pady=(16, 12))
        content.columnconfigure(0, weight=1)
        content.rowconfigure(0, weight=1)

        self.board = tk.Canvas(content, bg=PAGE, highlightthickness=0)
        self.board.grid(row=0, column=0, sticky="nsew", padx=(0, 22))
        self.board.bind("<Configure>", self._draw_board)
        self.board.bind("<Button-1>", self._on_click)
        self._build_sidebar(content)

        self._label(page, textvariable=self.message, color=INK, size=11).grid(
            row=2, column=0, sticky="w"
        )
        self._label(page, text="Стрелки — выбор клетки  ·  1–9 — ввод  ·  Del — стереть  ·  Ctrl+Z — отменить").grid(
            row=3, column=0, sticky="w", pady=(4, 0)
        )

        root.bind("<KeyPress>", self._on_key)
        self.start()
        self._tick()

    def _label(self, parent, *, color=MUTED, size=10, bold=False, **kwargs):
        return tk.Label(
            parent, bg=parent.cget("bg"), fg=color,
            font=(TITLE_FONT if bold else FONT, size), **kwargs,
        )

    def _button(self, parent, text, command, *, primary=False):
        background, active = (ACCENT, ACCENT_HOVER) if primary else (SOFT, SOFT_HOVER)
        foreground = CARD if primary else INK
        return tk.Button(
            parent, text=text, command=command, bg=background, fg=foreground,
            activebackground=active, activeforeground=foreground,
            relief="flat", bd=0, padx=9, pady=6,
            font=(TITLE_FONT, 10), cursor="hand2",
        )

    def _build_header(self, page):
        header = tk.Frame(page, bg=PAGE)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(0, weight=1)
        self._label(header, text="Судоку", size=30, bold=True, color=INK).grid(
            row=0, column=0, sticky="w"
        )
        self._label(
            header, text="Заполните каждую строку, столбец и блок 3×3 без повторов.",
        ).grid(row=1, column=0, sticky="w")
        clock = tk.Frame(header, bg=CARD, padx=16, pady=5)
        clock.grid(row=0, column=1, rowspan=2, sticky="e")
        self._label(clock, text="Время").pack()
        self._label(clock, textvariable=self.timer, size=16, bold=True, color=INK).pack()

    def _build_sidebar(self, content):
        sidebar = tk.Frame(content, bg=CARD, padx=17, pady=15)
        sidebar.grid(row=0, column=1, sticky="ne")

        self._label(sidebar, text="Сложность", size=12, bold=True, color=INK).pack(anchor="w")
        levels = tk.Frame(sidebar, bg=CARD)
        levels.pack(fill="x", pady=(6, 9))
        for column, level in enumerate(DIFFICULTIES):
            button = self._button(levels, level, lambda selected=level: self.start(selected))
            button.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 4, 0))
            levels.columnconfigure(column, weight=1)
            self.level_buttons[level] = button

        self._button(sidebar, "Новая игра", self.start, primary=True).pack(fill="x")
        self._label(sidebar, textvariable=self.remaining).pack(anchor="w", pady=(10, 15))
        self._label(sidebar, text="Цифры", size=12, bold=True, color=INK).pack(anchor="w")

        keypad = tk.Frame(sidebar, bg=CARD)
        keypad.pack(fill="x", pady=(6, 7))
        for digit in range(1, SIZE + 1):
            row, column = divmod(digit - 1, BOX_SIZE)
            self._button(keypad, str(digit), lambda value=digit: self.enter(value)).grid(
                row=row, column=column, sticky="ew", padx=2, pady=2
            )
            keypad.columnconfigure(column, weight=1)

        actions = tk.Frame(sidebar, bg=CARD)
        actions.pack(fill="x")
        actions.columnconfigure((0, 1), weight=1)
        self._button(actions, "Стереть", self.erase).grid(row=0, column=0, sticky="ew", padx=(0, 2))
        self._button(actions, "Проверить", self.check, primary=True).grid(
            row=2, column=0, sticky="ew", padx=(0, 2), pady=(4, 0)
        )
        notes_button = tk.Checkbutton(
            actions, text="Заметки", variable=self.notes_mode, indicatoron=False,
            bg=SOFT, fg=INK, selectcolor="#b9ddca", activebackground=SOFT_HOVER,
            relief="flat", bd=0, padx=9, pady=6, font=(TITLE_FONT, 10), cursor="hand2",
        )
        notes_button.grid(row=0, column=1, sticky="ew", padx=(2, 0))
        self._button(actions, "Отменить", self.undo).grid(
            row=1, column=0, sticky="ew", padx=(0, 2), pady=(4, 0)
        )
        self._button(actions, "Подсказка", self.hint).grid(
            row=1, column=1, sticky="ew", padx=(2, 0), pady=(4, 0)
        )
        self._button(actions, "Начать заново", self.restart).grid(
            row=2, column=1, sticky="ew", padx=(2, 0), pady=(4, 0)
        )

    def start(self, difficulty=None):
        self.difficulty = difficulty or self.difficulty
        self.game = Game(new_puzzle(self.difficulty))
        self._reset_board()
        for level, button in self.level_buttons.items():
            active = level == self.difficulty
            button.configure(
                bg=ACCENT if active else SOFT,
                fg=CARD if active else INK,
                activebackground=ACCENT_HOVER if active else SOFT_HOVER,
                activeforeground=CARD if active else INK,
            )

    def restart(self):
        self.game.restart()
        self._reset_board()

    def _reset_board(self):
        self.errors = frozenset()
        self.selected = next(index for index, value in enumerate(self.game.values) if not value)
        self.started_at = time.monotonic()
        self.finished_after = None
        self.message.set(INITIAL_MESSAGE)
        self.timer.set("00:00")
        self.notes_mode.set(False)
        self._refresh()

    def enter(self, digit):
        if self.finished_after is not None:
            return
        if self.notes_mode.get():
            changed = self.game.toggle_note(self.selected, digit)
        else:
            changed = self.game.set_value(self.selected, digit)
        if changed:
            self._after_change()

    def erase(self):
        if self.finished_after is None and self.game.clear(self.selected):
            self._after_change()

    def check(self):
        result = self.game.check()
        self.errors = result.incorrect | result.conflicts
        if self.game.is_complete():
            self.message.set("Судоку решено!")
        elif result.incorrect:
            self.message.set(f"Неверных цифр: {len(result.incorrect)}. Проверьте выделенные клетки.")
        else:
            self.message.set(f"Ошибок пока нет. Осталось клеток: {result.empty}.")
        self._draw_board()

    def hint(self):
        if self.finished_after is not None:
            return
        index = self.game.hint(self.selected)
        if index is not None:
            self.selected = index
            self._after_change()
            if self.finished_after is None:
                row, column = divmod(index, SIZE)
                self.message.set(f"Подсказка заполнена: строка {row + 1}, столбец {column + 1}.")

    def undo(self):
        if self.finished_after is not None:
            return
        index = self.game.undo()
        if index is not None:
            self.selected = index
            self._after_change()

    def _after_change(self):
        self.errors = frozenset()
        if self.game.is_complete():
            self.finished_after = time.monotonic() - self.started_at
            self.message.set("Судоку решено!")
        else:
            self.message.set(INITIAL_MESSAGE)
        self._refresh()

    def _refresh(self):
        self.remaining.set(f"Пустых клеток: {self.game.values.count(0)}")
        self._draw_board()

    def _tick(self):
        elapsed = self.finished_after
        if elapsed is None:
            elapsed = time.monotonic() - self.started_at
        minutes, seconds = divmod(int(elapsed), 60)
        self.timer.set(f"{minutes:02}:{seconds:02}")
        self.root.after(250, self._tick)

    def _on_click(self, event):
        left, top, cell = self.board_bounds
        if not cell:
            return
        row, column = (event.y - top) // cell, (event.x - left) // cell
        if 0 <= row < SIZE and 0 <= column < SIZE:
            self.selected = row * SIZE + column
            self.board.focus_set()
            self._draw_board()

    def _on_key(self, event):
        directions = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}
        undo_key = event.keysym.lower() in {"z", "cyrillic_ya"}
        if self.windowing_system == "win32":
            undo_key = undo_key or event.keycode == ord("Z")

        if event.state & 0x0004 and undo_key:
            self.undo()
        elif event.keysym in directions:
            row, column = divmod(self.selected, SIZE)
            dr, dc = directions[event.keysym]
            row = min(max(row + dr, 0), SIZE - 1)
            column = min(max(column + dc, 0), SIZE - 1)
            self.selected = row * SIZE + column
            self._draw_board()
        elif event.char and event.char in "123456789":
            self.enter(int(event.char))
        elif event.keysym in {"BackSpace", "Delete", "KP_Delete"}:
            self.erase()
        else:
            return None
        return "break"

    def _draw_board(self, _event=None):
        if self.game is None:
            return
        width, height = self.board.winfo_width(), self.board.winfo_height()
        cell = (min(width, height) - 6) // SIZE
        if cell <= 0:
            return
        side = cell * SIZE
        left, top = (width - side) // 2, (height - side) // 2
        self.board_bounds = (left, top, cell)
        self.board.delete("all")
        digit_size = max(12, int(cell * 0.46))
        note_size = max(7, int(cell * 0.18))

        for index, digit in enumerate(self.game.values):
            row, column = divmod(index, SIZE)
            x, y = left + column * cell, top + row * cell
            fill = CARD if (row // BOX_SIZE + column // BOX_SIZE) % 2 else "#f4f8f4"
            if index in PEERS[self.selected]:
                fill = "#dfede5"
            if index == self.selected:
                fill = "#99cdb7"
            if index in self.errors:
                fill = "#f4bdb8" if index == self.selected else "#fbe1dd"
            self.board.create_rectangle(x, y, x + cell, y + cell, fill=fill, outline="")
            if digit:
                given = bool(self.game.puzzle.givens[index])
                self.board.create_text(
                    x + cell / 2, y + cell / 2, text=digit,
                    fill=INK if given else ACCENT,
                    font=(TITLE_FONT if given else FONT, digit_size),
                )

            else:
                for note in self.game.notes[index]:
                    note_row, note_column = divmod(note - 1, BOX_SIZE)
                    self.board.create_text(
                        x + (note_column + 0.5) * cell / BOX_SIZE,
                        y + (note_row + 0.5) * cell / BOX_SIZE,
                        text=note, fill=MUTED, font=(FONT, note_size),
                    )

        for index in range(SIZE + 1):
            offset = index * cell
            strong = index % BOX_SIZE == 0
            fill = "#34564d" if strong else "#aec4ba"
            line_width = 3 if strong else 1
            self.board.create_line(left, top + offset, left + side, top + offset, fill=fill, width=line_width)
            self.board.create_line(left + offset, top, left + offset, top + side, fill=fill, width=line_width)


def main():
    smoke_test = sys.argv[1:] == ["--smoke-test"]
    root = tk.Tk()
    if smoke_test:
        root.withdraw()
    SudokuApp(root)
    if smoke_test:
        root.update_idletasks()
        root.destroy()
    else:
        root.mainloop()


if __name__ == "__main__":
    main()
