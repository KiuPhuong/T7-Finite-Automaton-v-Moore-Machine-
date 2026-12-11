"""Thuat toan mo phong may Moore (muc 4.1 bao cao).
Quy uoc: output tai q0 duoc xuat truoc => input dai n cho output dai n + 1."""
from dataclasses import dataclass, field


@dataclass
class Row:
    step: int
    symbol: str
    state: str
    output: str


@dataclass
class Result:
    rows: list = field(default_factory=list)
    error: str = None

    @property
    def outputs(self):
        return [r.output for r in self.rows]


def parse_input(m, text):
    """'5,10,R' -> ['5','10','R']; neu moi ky tu Sigma dai 1 va khong co dau phan cach: '10101' -> tung ky tu."""
    text = text.strip()
    if all(len(a) == 1 for a in m.alphabet) and not any(c in text for c in ", \t"):
        return list(text)
    return [t for t in text.replace(",", " ").split() if t]


def simulate(m, word):
    """O(n) thoi gian, O(n) bo nho cho trace. Dung tai ky tu loi va giu trace da co."""
    q = m.start
    res = Result(rows=[Row(0, "-", q, m.out(q))])
    for i, a in enumerate(word, start=1):
        if a not in m.alphabet:
            res.error = f"Buoc {i}: ky tu '{a}' khong thuoc Sigma. Dung, giu trace den buoc {i - 1}."
            return res
        q = m.next(q, a)
        res.rows.append(Row(i, a, q, m.out(q)))
    return res
