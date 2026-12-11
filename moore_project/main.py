"""CLI:  python main.py <may.json> "<input>" [--step] [--mealy]
   vi du: python main.py data/vending_15k.json "5,10,10,10,R"
Khong tham so -> mo giao dien (gui.py)."""

import argparse
import sys

from moore.machine import load_machine, validate
from moore.simulator import parse_input, simulate
from moore.converter import moore_to_mealy_minimized


def print_row(r):
    print(f"{r.step:>4} | {r.symbol:^8} | {r.state:^6} | {r.output}")


def main():
    if len(sys.argv) == 1:
        import gui

        gui.main()
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("machine")
    ap.add_argument("input", nargs="?", default="")
    ap.add_argument(
        "--step", action="store_true", help="chay tung buoc (Enter de di tiep)"
    )
    ap.add_argument(
        "--mealy", action="store_true", help="chuyen Moore -> Mealy toi gian"
    )
    a = ap.parse_args()

    m = load_machine(a.machine)
    errs = validate(m)
    if errs:
        print("May khong hop le:")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    if a.mealy:
        rows, start = moore_to_mealy_minimized(m)
        print(
            f"Moore {len(m.states)} trang thai -> Mealy toi gian {len(rows)} trang thai (dau: {start})"
        )
        for q, r in rows.items():
            cells = "  ".join(f"{s}:{o}/{n}" for s, (o, n) in r["t"].items())
            print(f"  {q:<5} {{{', '.join(r['members'])}}}  {cells}")
    res = simulate(m, parse_input(m, a.input))
    print(f"{'Buoc':>4} | {'Doc':^8} | {'State':^6} | Output")
    for r in res.rows:
        print_row(r)
        if a.step and r is not res.rows[-1]:
            input("   [Enter de di tiep] ")
    print("Output:", ", ".join(res.outputs), f"(do dai {len(res.rows)} = n + 1)")
    if res.error:
        print("LOI:", res.error)
        sys.exit(2)


if __name__ == "__main__":
    main()
