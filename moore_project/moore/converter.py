"""Chuyen Moore -> Mealy va toi gian bang tinh chinh phan hoach (muc 4.4 bao cao)."""


def moore_to_mealy_minimized(m):
    """Buoc 1: lambda'(q,a) = lambda(delta(q,a)).  Buoc 2-4: gop cac trang thai tuong duong.
    Tra ve (rows, start): rows[q] = {"members": [...], "t": {a: (output, next_class_rep)}}."""
    names = list(m.states)
    cls = {q: 0 for q in names}
    count = 1
    while True:
        sig, new, c = {}, {}, 0
        for q in names:
            key = (cls[q],) + tuple((m.out(m.next(q, a)), cls[m.next(q, a)]) for a in m.alphabet)
            if key not in sig:
                sig[key] = c
                c += 1
            new[q] = sig[key]
        cls = new
        if c == count:
            break
        count = c
    rep, members = {}, {}
    for q in names:
        rep.setdefault(cls[q], q)
        members.setdefault(cls[q], []).append(q)
    rows = {}
    for c, q in rep.items():
        rows[q] = {"members": members[c], "t": {}}
        for a in m.alphabet:
            d = m.next(q, a)
            rows[q]["t"][a] = (m.out(d), rep[cls[d]])
    return rows, rep[cls[m.start]]


def mealy_run(rows, start, word):
    q, out = start, []
    for a in word:
        o, q = rows[q]["t"][a]
        out.append(o)
    return out
