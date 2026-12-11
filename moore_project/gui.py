"""Giao dien Tkinter: nap may, chay tung buoc, so do trang thai, Moore -> Mealy."""
import math
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from moore.machine import load_machine, validate
from moore.simulator import parse_input, simulate
from moore.converter import moore_to_mealy_minimized

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
R = 26  # ban kinh nut


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Moore Machine Simulator (T7)")
        self.geometry("1100x640")
        self.m, self.res, self.k = None, None, 0

        top = ttk.Frame(self, padding=6)
        top.pack(fill="x")
        ttk.Button(top, text="Mở file máy...", command=self.open_file).pack(side="left")
        for label, f in (("Máy bán hàng", "vending_15k.json"), ("Phát hiện 101", "detect_101.json"),
                         ("Máy sai", "broken.json")):
            ttk.Button(top, text=label, command=lambda f=f: self.load(os.path.join(DATA, f))).pack(side="left", padx=2)
        self.info = ttk.Label(top, text="Chưa nạp máy")
        self.info.pack(side="left", padx=10)

        bar = ttk.Frame(self, padding=(6, 0))
        bar.pack(fill="x")
        ttk.Label(bar, text="Input:").pack(side="left")
        self.inp = tk.StringVar(value="5,10,10,10,R")
        e = ttk.Entry(bar, textvariable=self.inp, width=40)
        e.pack(side="left", padx=4)
        e.bind("<Return>", lambda _: self.run_all())
        self.inp.trace_add("write", lambda *_: self.reset())
        ttk.Button(bar, text="Chạy hết", command=self.run_all).pack(side="left")
        ttk.Button(bar, text="Bước kế tiếp", command=self.step).pack(side="left", padx=2)
        ttk.Button(bar, text="Đặt lại", command=self.reset).pack(side="left")
        ttk.Button(bar, text="Moore → Mealy", command=self.show_mealy).pack(side="left", padx=12)

        body = ttk.Frame(self, padding=6)
        body.pack(fill="both", expand=True)
        self.cv = tk.Canvas(body, bg="white", width=640, height=460, highlightthickness=1, highlightbackground="black")
        self.cv.pack(side="left", fill="both", expand=True)
        right = ttk.Frame(body)
        right.pack(side="left", fill="y", padx=(8, 0))
        self.tree = ttk.Treeview(right, columns=("i", "a", "q", "o"), show="headings", height=16)
        for c, t, w in (("i", "Bước", 50), ("a", "Đọc", 60), ("q", "State", 70), ("o", "Output λ", 160)):
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor="center")
        self.tree.pack()
        self.out = tk.Label(right, text="", wraplength=380, justify="left", anchor="w")
        self.out.pack(fill="x", pady=4)
        self.err = tk.Label(right, text="", wraplength=380, justify="left", anchor="w", font=("TkDefaultFont", 10, "bold"))
        self.err.pack(fill="x")
        self.load(os.path.join(DATA, "vending_15k.json"))

    # ---- nap may ----
    def open_file(self):
        p = filedialog.askopenfilename(initialdir=DATA, filetypes=[("JSON", "*.json")])
        if p:
            self.load(p)

    def load(self, path):
        self.res, self.k = None, 0
        m = load_machine(path)
        errs = validate(m)
        if errs:
            self.m = None
            self.info.config(text=f"{m.name}: KHÔNG HỢP LỆ")
            messagebox.showerror("Máy không hợp lệ", "\n".join("- " + e for e in errs))
        else:
            self.m = m
            self.info.config(text=f"{m.name}: |Q|={len(m.states)}, Σ={{{', '.join(m.alphabet)}}}, q0={m.start}")
            if m.name.startswith("detect"):
                self.inp.set("10101")
            elif m.name.startswith("vending"):
                self.inp.set("5,10,10,10,R")
        self.refresh()

    # ---- chay ----
    def _prep(self):
        if not self.m:
            messagebox.showwarning("Chưa có máy", "Hãy nạp một máy hợp lệ trước.")
            return False
        return True

    def run_all(self):
        if self._prep():
            self.res = simulate(self.m, parse_input(self.m, self.inp.get()))
            self.k = len(self.res.rows)
            self.refresh()

    def step(self):
        if not self._prep():
            return
        if self.res is None:
            self.res = simulate(self.m, parse_input(self.m, self.inp.get()))
            self.k = 0
        if self.k < len(self.res.rows):
            self.k += 1
        self.refresh()

    def reset(self):
        self.res, self.k = None, 0
        if hasattr(self, "tree"):
            self.refresh()

    def refresh(self):
        self.tree.delete(*self.tree.get_children())
        rows = self.res.rows[:self.k] if self.res else []
        for r in rows:
            self.tree.insert("", "end", values=(r.step, r.symbol, r.state, r.output))
        if rows:
            self.tree.selection_set(self.tree.get_children()[-1])
        self.out.config(text=("Output: " + ", ".join(r.output for r in rows) + f"\n(độ dài {len(rows)})") if rows else "")
        done = self.res and self.k == len(self.res.rows)
        self.err.config(text=self.res.error if done and self.res.error else "", fg="black")
        self.draw(rows[-1].state if rows else None)

    # ---- ve so do ----
    def layout(self):
        m, lay, q = self.m, {self.m.start: 0}, [self.m.start]
        while q:
            u = q.pop(0)
            for a in m.alphabet:
                v = m.next(u, a)
                if v not in lay:
                    lay[v] = lay[u] + 1
                    q.append(v)
        top = max(lay.values())
        for s in m.states:
            lay.setdefault(s, top + 1)
        L = max(lay.values())
        cols = {}
        for s in m.states:
            cols.setdefault(lay[s], []).append(s)
        W, H = int(self.cv.winfo_width() or 640), int(self.cv.winfo_height() or 460)
        P = {}
        for c, names in cols.items():
            for i, s in enumerate(names):
                P[s] = (80 + (W - 220) * c / L if L else W / 2, 40 + (H - 80) * (i + .5) / len(names))
        return P

    def draw(self, cur):
        cv = self.cv
        cv.delete("all")
        if not self.m:
            return
        m, P, K = self.m, self.layout(), {}
        for q in m.states:
            for a in m.alphabet:
                K.setdefault((q, m.next(q, a)), []).append(a)
        for (q, d), labs in K.items():
            on = q == cur
            col, w = ("black", 2) if on else ("#aaaaaa", 1)
            (x1, y1), (x2, y2) = P[q], P[d]
            if q == d:
                cv.create_line(x1 - 10, y1 - R, x1 - 30, y1 - R - 45, x1 + 30, y1 - R - 45, x1 + 10, y1 - R,
                               smooth=True, arrow=tk.LAST, fill=col, width=w)
                lx, ly = x1, y1 - R - 42
            else:
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                dx, dy = x2 - x1, y2 - y1
                n = math.hypot(dx, dy) or 1
                off = 24 if (d, q) in K else (36 if dx < 0 else 0)
                cx, cy = mx - dy / n * off * 2, my + dx / n * off * 2
                a1, a2 = math.hypot(cx - x1, cy - y1) or 1, math.hypot(cx - x2, cy - y2) or 1
                cv.create_line(x1 + (cx - x1) / a1 * R, y1 + (cy - y1) / a1 * R, cx, cy,
                               x2 + (cx - x2) / a2 * (R + 3), y2 + (cy - y2) / a2 * (R + 3),
                               smooth=True, arrow=tk.LAST, fill=col, width=w)
                lx, ly = mx - dy / n * (off + 10), my + dx / n * (off + 10)
            cv.create_text(lx, ly, text=",".join(labs), fill=col, font=("TkDefaultFont", 9, "bold" if on else "normal"))
        x0, y0 = P[m.start]
        cv.create_line(x0 - 55, y0, x0 - R - 2, y0, arrow=tk.LAST)
        for q, (x, y) in P.items():
            cv.create_oval(x - R, y - R, x + R, y + R, fill="#cccccc" if q == cur else "white", width=3 if q == cur else 1)
            if q == m.start:
                cv.create_oval(x - R + 4, y - R + 4, x + R - 4, y + R - 4)
            cv.create_text(x, y, text=q, font=("TkDefaultFont", 10, "bold"))
            cv.create_text(x, y + R + 12, text=m.out(q), font=("TkDefaultFont", 8))

    def show_mealy(self):
        if not self._prep():
            return
        rows, start = moore_to_mealy_minimized(self.m)
        s = f"Moore: {len(self.m.states)} trạng thái  →  Mealy tối giản: {len(rows)} trạng thái\n\n"
        for q, r in rows.items():
            s += f"{q}{' (đầu)' if q == start else ''}  gồm {{{', '.join(r['members'])}}}\n"
            for a, (o, n) in r["t"].items():
                s += f"     {a} / {o}  →  {n}\n"
        messagebox.showinfo("Moore → Mealy (tối giản)", s)


def main():
    App().mainloop()


if __name__ == "__main__":
    main()
