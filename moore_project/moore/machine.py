"""Mo hinh may Moore M = (Q, Sigma, Delta, delta, lambda, q0) va Validator."""
import json
from dataclasses import dataclass


@dataclass
class Machine:
    name: str
    alphabet: list      # Sigma
    start: str          # q0
    states: dict        # q -> {"out": lambda(q), "next": {a: delta(q, a)}}

    def out(self, q):                 # lambda(q)
        return self.states[q]["out"]

    def next(self, q, a):             # delta(q, a)
        return self.states[q]["next"][a]


def from_dict(d):
    return Machine(d.get("name", "unnamed"), list(d.get("alphabet", [])),
                   d.get("start", ""), dict(d.get("states", {})))


def load_machine(path):
    with open(path, encoding="utf-8") as f:
        return from_dict(json.load(f))


def validate(m):
    """Tra ve danh sach loi (rong = hop le). Kiem tra cac dieu kien o muc 4.2 bao cao."""
    errors = []
    if not m.alphabet:
        errors.append("alphabet rong hoac thieu")
    if not m.states:
        errors.append("states rong")
    if m.start not in m.states:
        errors.append(f"Trang thai dau q0 '{m.start}' khong thuoc Q")
    for q, s in m.states.items():
        if not isinstance(s.get("out"), str) or s["out"] == "":
            errors.append(f"Trang thai {q} thieu output lambda")
        nxt = s.get("next", {})
        for a in m.alphabet:
            if a not in nxt:
                errors.append(f"Thieu delta({q}, {a})")
            elif nxt[a] not in m.states:
                errors.append(f"delta({q}, {a}) = {nxt[a]} khong thuoc Q")
        for a in nxt:
            if a not in m.alphabet:
                errors.append(f"delta({q}) dung ky tu '{a}' ngoai Sigma")
    return errors
