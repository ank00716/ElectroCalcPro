"""Category G: digital electronics tools (number systems, gates, Boolean algebra)."""
import itertools
import re
from core import calc, N, T, C, Result, series, fmt_table

G = "Digital Electronics"


# ------------------------------------------------------------ number systems
def _clean(s):
    return s.strip().replace(" ", "").replace("_", "")


@calc(G, "Binary to Decimal", "②→⑩", "Convert binary (with optional fraction) to decimal",
      [T("b", "Binary number", "101101.01")])
def _b2d(v):
    s = _clean(v["b"])
    if not re.fullmatch(r"[01]+(\.[01]+)?", s):
        raise ValueError("binary numbers may contain only 0 and 1 (one optional '.')")
    ip, _, fp = s.partition("."); terms, total = [], 0.0
    for i, b in enumerate(reversed(ip)):
        total += int(b) * 2 ** i; terms.append(f"{b}×2^{i} = {int(b) * 2 ** i}")
    for i, b in enumerate(fp, 1):
        total += int(b) * 2 ** -i; terms.append(f"{b}×2^-{i} = {int(b) * 2 ** -i}")
    rows = [("Decimal", f"{total:g}")]
    if not fp:
        n = int(ip, 2); rows += [("Hexadecimal", f"{n:X}"), ("Octal", f"{n:o}")]
    return Result(rows, ["Decimal = Σ bit × 2^position"], terms[::-1] if not fp else terms)


@calc(G, "Decimal to Binary", "⑩→②", "Convert decimal to binary (two's complement for negatives)",
      [N("d", "Decimal number", "45.625"), C("w", "Bit width for negative integers", ["8", "16", "32"])])
def _d2b(v):
    d = v["d"]; s = []
    if d < 0:
        if d != int(d):
            raise ValueError("negative fractions are not supported")
        w = int(v["w"]); n = int(d)
        if n < -(2 ** (w - 1)):
            raise ValueError(f"does not fit in {w} bits")
        tc = format(n & (2 ** w - 1), f"0{w}b")
        return Result([("Two's complement", tc), ("Hexadecimal", f"{int(tc, 2):X}")],
                      ["Two's complement = invert bits of |n| and add 1"], [f"|{n}| = {format(-n, f'0{w}b')}", f"Invert + 1 = {tc}"])
    ip = int(d); fr = d - ip; n = ip
    if n == 0:
        s.append("0 → 0")
    while n > 0:
        s.append(f"{n} ÷ 2 = {n // 2}  remainder {n % 2}"); n //= 2
    ib = bin(ip)[2:]; fb = ""
    if fr:
        s.append("Fraction: multiply by 2 repeatedly")
        for _ in range(16):
            fr *= 2; bit = int(fr); fb += str(bit); s.append(f"  ×2 = {fr:g} → bit {bit}"); fr -= bit
            if fr == 0:
                break
    out = ib + ("." + fb if fb else "")
    rows = [("Binary", out)]
    if not fb:
        rows += [("Hexadecimal", f"{ip:X}"), ("Octal", f"{ip:o}")]
    return Result(rows, ["Divide by 2 repeatedly; read remainders bottom → top"], s)


BASES = {"Binary": 2, "Octal": 8, "Decimal": 10, "Hexadecimal": 16}


@calc(G, "Hexadecimal Converter", "0xF", "Convert between binary, octal, decimal and hex",
      [C("base", "Input base", list(BASES), "Hexadecimal"), T("val", "Value", "3F9")])
def _hex(v):
    try:
        n = int(_clean(v["val"]), BASES[v["base"]])
    except ValueError:
        raise ValueError(f"'{v['val']}' is not a valid {v['base']} number")
    grouped = " ".join(format(n, "b")[::-1][i:i + 4] for i in range(0, len(format(n, "b")), 4))[::-1]
    return Result([("Binary", format(n, "b")), ("Binary (nibbles)", grouped), ("Octal", format(n, "o")),
                   ("Decimal", str(n)), ("Hexadecimal", format(n, "X"))],
                  ["Hex digit = 4 bits (nibble):  A=1010, B=1011 … F=1111"],
                  [f"{v['val']} ({v['base']}) = {n} (decimal)"] + [f"hex digit {h} = {int(h, 16):04b}" for h in format(n, "X")])


@calc(G, "Binary Add / Subtract", "±", "Binary addition and subtraction with working",
      [T("a", "Binary A", "101101"), T("b", "Binary B", "011011"), C("op", "Operation", ["Add", "Subtract"])])
def _bas(v):
    a, b = _clean(v["a"]), _clean(v["b"])
    if not (re.fullmatch(r"[01]+", a) and re.fullmatch(r"[01]+", b)):
        raise ValueError("enter binary digits only")
    w = max(len(a), len(b)) + 1; A, B = int(a, 2), int(b, 2); s = []
    if v["op"] == "Add":
        carry, res, cl = 0, "", ""
        for x, y in zip(reversed(a.zfill(w)), reversed(b.zfill(w))):
            t = int(x) + int(y) + carry; res = str(t % 2) + res; carry = t // 2; cl = str(carry) + cl
        s = [f"carries: {cl}", f"  A    = {a.zfill(w)}", f"+ B    = {b.zfill(w)}", f"  Sum  = {res}"]
        return Result([("Binary sum", res.lstrip("0") or "0"), ("Decimal check", f"{A} + {B} = {A + B}")],
                      ["0+0=0, 0+1=1, 1+1=10 (carry 1), 1+1+1=11"], s)
    mask = 2 ** w - 1; comp = (~B + 1) & mask; diff = (A + comp) & mask
    neg = A < B
    s = [f"A       = {a.zfill(w)}", f"B       = {b.zfill(w)}", f"~B      = {format(~B & mask, f'0{w}b')}",
         f"-B (2's) = {format(comp, f'0{w}b')}   (invert B, add 1)", f"A + (−B) = {format(diff, f'0{w}b')}  (carry out discarded)"]
    rows = [("Result (binary)", format(diff, f"0{w}b") if neg else format(diff, "b")), ("Decimal check", f"{A} − {B} = {A - B}")]
    if neg:
        rows.append(("Note", "Negative: result shown in two's complement"))
    return Result(rows, ["A − B = A + (two's complement of B)"], s)


# ---------------------------------------------------------------- logic gates
GATES = {"AND": lambda a, b: a & b, "OR": lambda a, b: a | b, "NOT": lambda a, b: 1 - a,
         "NAND": lambda a, b: 1 - (a & b), "NOR": lambda a, b: 1 - (a | b),
         "XOR": lambda a, b: a ^ b, "XNOR": lambda a, b: 1 - (a ^ b)}
GATE_EXPR = {"AND": "Y = A · B", "OR": "Y = A + B", "NOT": "Y = A̅", "NAND": "Y = (A · B)̅",
             "NOR": "Y = (A + B)̅", "XOR": "Y = A ⊕ B", "XNOR": "Y = (A ⊕ B)̅"}


@calc(G, "Logic Gate Simulator", "🚪", "Simulate AND, OR, NOT, NAND, NOR, XOR, XNOR",
      [C("g", "Gate", list(GATES), "NAND"), C("a", "Input A", ["0", "1"], "1"), C("b", "Input B", ["0", "1"], "1")])
def _gate(v):
    g, a, b = v["g"], int(v["a"]), int(v["b"]); y = GATES[g](a, b)
    combos = [(0, 0), (0, 1), (1, 0), (1, 1)]
    if g == "NOT":
        tab = fmt_table(["A", "Y"], [[0, GATES[g](0, 0)], [1, GATES[g](1, 0)]], a)
    else:
        tab = fmt_table(["A", "B", "Y"], [[x, z, GATES[g](x, z)] for x, z in combos], a * 2 + b)
    xs = [0, 1, 2, 3, 4]
    sa = [c[0] for c in combos] + [1]; sb = [c[1] for c in combos] + [1]; sy = [GATES[g](*c) for c in combos] + [GATES[g](1, 1)]
    ser = [series("A", xs, [x + 4 for x in sa], "step"), series("Y", xs, sy, "step")] if g == "NOT" else [
        series("A", xs, [x + 4 for x in sa], "step"), series("B", xs, [x + 2 for x in sb], "step"), series("Y", xs, sy, "step")]
    return Result([("Gate", g), ("Expression", GATE_EXPR[g]), ("Output Y", str(y))], [GATE_EXPR[g]],
                  [f"Inputs: A={a}" + ("" if g == "NOT" else f", B={b}"), f"Output Y = {y}", ""] + tab,
                  {"title": f"{g} gate timing diagram (offset traces)", "xlabel": "Input combination #", "ylabel": "Logic level (stacked)", "series": ser})


# -------------------------------------------------------------- Boolean engine
_TOK = re.compile(r"\s*(XNOR|NAND|NOR|XOR|AND|OR|NOT|[A-Z]|[01]|[()!~'&*·|+^])")


def _tokens(s):
    s = s.upper().strip(); i = 0; out = []
    while i < len(s):
        m = _TOK.match(s, i)
        if not m:
            if not s[i:].strip():
                break
            raise ValueError(f"unexpected character '{s[i:].strip()[0]}'")
        out.append(m.group(1)); i = m.end()
    if not out:
        raise ValueError("enter a Boolean expression, e.g.  A AND (B OR NOT C)  or  A'B + AB'")
    return out


class _P:
    def __init__(s, t): s.t, s.i = t, 0
    def peek(s): return s.t[s.i] if s.i < len(s.t) else None
    def eat(s): x = s.peek(); s.i += 1; return x

    def parse(s):
        n = s.or_()
        if s.peek() is not None:
            raise ValueError(f"unexpected '{s.peek()}'")
        return n

    def or_(s):
        n = s.xor()
        while s.peek() in ("OR", "+", "|", "NOR"):
            op = s.eat(); n = ("or", n, s.xor())
            if op == "NOR": n = ("not", n)
        return n

    def xor(s):
        n = s.and_()
        while s.peek() in ("XOR", "^", "XNOR"):
            op = s.eat(); n = ("xor", n, s.and_())
            if op == "XNOR": n = ("not", n)
        return n

    def and_(s):
        n = s.un()
        while True:
            p = s.peek()
            if p in ("AND", "&", "*", "·", "NAND"):
                s.eat(); n = ("and", n, s.un())
                if p == "NAND": n = ("not", n)
            elif p is not None and (p in ("(", "NOT", "!", "~", "0", "1") or (len(p) == 1 and p.isalpha())):
                n = ("and", n, s.un())
            else:
                return n

    def un(s):
        if s.peek() in ("NOT", "!", "~"):
            s.eat(); return ("not", s.un())
        n = s.prim()
        while s.peek() == "'":
            s.eat(); n = ("not", n)
        return n

    def prim(s):
        p = s.eat()
        if p is None: raise ValueError("expression ended unexpectedly")
        if p == "(":
            n = s.or_()
            if s.eat() != ")": raise ValueError("missing ')'")
            return n
        if p in ("0", "1"): return ("const", int(p))
        if len(p) == 1 and p.isalpha(): return ("var", p)
        raise ValueError(f"unexpected '{p}'")


def _ev(n, e):
    t = n[0]
    if t == "var": return e[n[1]]
    if t == "const": return n[1]
    if t == "not": return 1 - _ev(n[1], e)
    a, b = _ev(n[1], e), _ev(n[2], e)
    return a & b if t == "and" else a | b if t == "or" else a ^ b


def _vars(n):
    if n[0] == "var": return {n[1]}
    if n[0] == "const": return set()
    return set().union(*[_vars(c) for c in n[1:]])


def parse_expr(text):
    ast = _P(_tokens(text)).parse(); vs = sorted(_vars(ast))
    if len(vs) > 6:
        raise ValueError("maximum 6 variables supported")
    return ast, vs


def table(ast, vs):
    return [(bits, _ev(ast, dict(zip(vs, bits)))) for bits in itertools.product((0, 1), repeat=len(vs))]


def qmc(mins, n):
    if not mins: return [], []
    cur, primes = {format(m, f"0{n}b") for m in mins}, set()
    while cur:
        nxt, used, lst = set(), set(), sorted(cur)
        for i, a in enumerate(lst):
            for b in lst[i + 1:]:
                d = [k for k in range(n) if a[k] != b[k]]
                if len(d) == 1 and "-" not in (a[d[0]], b[d[0]]):
                    nxt.add(a[:d[0]] + "-" + a[d[0] + 1:]); used |= {a, b}
        primes |= cur - used; cur = nxt
    cov = lambda p, m: all(x in ("-", y) for x, y in zip(p, format(m, f"0{n}b")))
    primes = sorted(primes); C_ = {p: {m for m in mins if cov(p, m)} for p in primes}
    chosen, left = [], set(mins)
    for m in mins:
        ps = [p for p in primes if m in C_[p]]
        if len(ps) == 1 and ps[0] not in chosen: chosen.append(ps[0])
    for p in chosen: left -= C_[p]
    while left:
        p = max(primes, key=lambda p: len(C_[p] & left)); chosen.append(p); left -= C_[p]
    return sorted(chosen, reverse=True), primes


def sop(imps, vs):
    if not imps: return "0"
    terms = []
    for p in imps:
        t = "".join(x + ("" if b == "1" else "'") for b, x in zip(p, vs) if b != "-")
        terms.append(t or "1")
    return " + ".join(terms)


def _tt_lines(vs, rows):
    return fmt_table(vs + ["F"], [list(b) + [y] for b, y in rows])


@calc(G, "Truth Table Generator", "📋", "Truth table for any Boolean expression (up to 6 variables)",
      [T("e", "Expression (AND OR NOT NAND NOR XOR XNOR ' ! + · ^)", "A AND (B OR NOT C)")])
def _tt(v):
    ast, vs = parse_expr(v["e"]); rows = table(ast, vs)
    mins = [i for i, (_, y) in enumerate(rows) if y]
    return Result([("Variables", ", ".join(vs) or "none"), ("Rows", str(len(rows))), ("Minterms (F=1)", "Σm(" + ", ".join(map(str, mins)) + ")"),
                   ("Type", "Tautology" if len(mins) == len(rows) else "Contradiction" if not mins else "Contingent")],
                  [f"F = {v['e']}"], _tt_lines(vs, rows))


@calc(G, "Boolean Algebra", "𝔹", "Simplify (Quine–McCluskey), canonical forms, equivalence check",
      [T("e", "Expression", "A'B + AB' + AB"), T("e2", "Compare with (optional)", "")])
def _bool(v):
    ast, vs = parse_expr(v["e"]); rows = table(ast, vs); n = len(vs)
    mins = [i for i, (_, y) in enumerate(rows) if y]; maxs = [i for i, (_, y) in enumerate(rows) if not y]
    imps, primes = qmc(mins, n)
    canon_sop = " + ".join("".join(x + ("" if b else "'") for b, x in zip(rows[i][0], vs)) for i in mins) or "0"
    canon_pos = "".join("(" + " + ".join(x + ("'" if b else "") for b, x in zip(rows[i][0], vs)) + ")" for i in maxs) or "1"
    res = [("Simplified (SOP)", sop(imps, vs) if mins != list(range(2 ** n)) else "1"), ("Canonical SOP", f"Σm({', '.join(map(str, mins))})"),
           ("Canonical POS", f"ΠM({', '.join(map(str, maxs))})")]
    steps = ["Truth table:"] + _tt_lines(vs, rows) + ["", f"Canonical SOP : {canon_sop}", f"Canonical POS : {canon_pos}",
                                                       "Prime implicants: " + (", ".join(f"{sop([p], vs)} [{p}]" for p in primes) or "-"), "Selected cover  : " + (sop(imps, vs) if imps else "-")]
    if v["e2"].strip():
        a2, v2 = parse_expr(v["e2"]); allv = sorted(set(vs) | set(v2)); same = True
        for bits in itertools.product((0, 1), repeat=len(allv)):
            env = dict(zip(allv, bits))
            if _ev(ast, env) != _ev(a2, env): same = False; break
        res.append(("Equivalent to 2nd expression?", "Yes ✔" if same else "No ✘"))
    return Result(res, ["Laws: A+A'=1, A·A'=0, A+AB=A, A+A'B=A+B, De Morgan: (AB)'=A'+B'", "Method: Quine–McCluskey minimisation"], steps)
