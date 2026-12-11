"""Kiem chung Moore -> Mealy (vet can) va do hieu nang simulator.
Chay trong thu muc moore_project:  python verify_and_bench.py
Dung de chup man hinh cho muc 6.3 (Hinh 15) va 6.4 (Hinh 16) cua bao cao."""
import itertools
import os
import statistics
import time

from moore.machine import load_machine
from moore.simulator import simulate
from moore.converter import moore_to_mealy_minimized, mealy_run

V = load_machine(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "vending_15k.json"))
MAXLEN = 8
REPEAT = 5


def brute_force():
    rows, start = moore_to_mealy_minimized(V)
    print(f"Moore {len(V.states)} trang thai -> Mealy toi gian {len(rows)} trang thai")
    print(f"Vet can moi chuoi co do dai 0..{MAXLEN} tren Sigma = {{{', '.join(V.alphabet)}}}")
    total = bad = 0
    for n in range(MAXLEN + 1):
        cnt = 0
        for w in itertools.product(V.alphabet, repeat=n):
            cnt += 1
            if simulate(V, list(w)).outputs[1:] != mealy_run(rows, start, w):
                bad += 1
        total += cnt
        print(f"  n = {n}: {cnt:>5} chuoi")
    print(f"Tong: {total} chuoi, so truong hop lech: {bad}  ->  {'DAT' if bad == 0 else 'LOI'}")


def bench():
    print(f"\nDo hieu nang simulate() - {REPEAT} lan moi do dai, don vi ms")
    print(f"{'n':>10} | {'min':>9} | {'trung binh':>10} | {'ms / 10^6 buoc':>15}")
    for n in (1_000, 10_000, 100_000, 1_000_000):
        word = ["5", "10"] * (n // 2)
        ts = []
        for _ in range(REPEAT):
            t = time.perf_counter()
            simulate(V, word)
            ts.append((time.perf_counter() - t) * 1000)
        mean = statistics.mean(ts)
        print(f"{n:>10} | {min(ts):>9.2f} | {mean:>10.2f} | {mean * 1e6 / n:>15.0f}")


if __name__ == "__main__":
    brute_force()
    bench()
