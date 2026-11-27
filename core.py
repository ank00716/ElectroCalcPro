"""ElectroCalc Pro - backend core: number parsing, formatting, calculator registry."""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Callable

# ----------------------------------------------------------------- categories
CATEGORIES = [
    ("Basic Electrical", "🔌", "Ohm's law, power, dividers, Kirchhoff"),
    ("Passive Components", "🧲", "Resistors, capacitors, inductors, RLC"),
    ("Semiconductors", "🔺", "LED, Zener, BJT, MOSFET, rectifiers"),
    ("555 Timer", "⏱", "Astable & monostable design"),
    ("Op-Amp", "🔼", "Amplifier configurations & gain"),
    ("Signal Generator", "〰", "Waveform generator & visualizer"),
    ("Digital Electronics", "💻", "Number systems, gates, Boolean algebra"),
    ("Unit Converter", "📐", "Voltage, current, R, C, L, f, P, E, t"),
]
CAT_ICON = {n: i for n, i, _ in CATEGORIES}

# ------------------------------------------------------------- number parsing
_SI = {"p": 1e-12, "n": 1e-9, "u": 1e-6, "µ": 1e-6, "μ": 1e-6, "m": 1e-3,
       "k": 1e3, "K": 1e3, "M": 1e6, "G": 1e9}
_NUM = re.compile(r"([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s*([pnuµμmkKMG]?)")


def parse(text) -> float:
    """Parse '4.7k', '100n', '2.2e-3', '10µ' ... into a float (SI units)."""
    s = str(text).strip()
    for junk in ("Ω", "ohms", "ohm", "Hz", "V", "A", "F", "H", "W", "s"):
        if s.endswith(junk) and len(s) > len(junk) and not s.endswith(("e" + junk,)):
            s = s[: -len(junk)].strip()
            break
    m = _NUM.fullmatch(s)
    if not m:
        raise ValueError(f"invalid number '{text}'")
    return float(m.group(1)) * _SI.get(m.group(2), 1.0)


def plist(text) -> list[float]:
    items = [x for x in re.split(r"[,;\s]+", str(text).strip()) if x]
    if not items:
        raise ValueError("enter at least one value")
    return [parse(x) for x in items]


_PREFIX = [(1e9, "G"), (1e6, "M"), (1e3, "k"), (1, ""), (1e-3, "m"),
           (1e-6, "µ"), (1e-9, "n"), (1e-12, "p")]


def eng(x: float, unit: str = "", digits: int = 4) -> str:
    """Engineering notation: 4700 -> '4.7 kΩ'."""
    if x is None:
        return "-"
    if x == 0:
        return f"0 {unit}".strip()
    if not math.isfinite(x):
        return f"{x} {unit}".strip()
    for f, p in _PREFIX:
        if abs(x) >= f * 0.999999:
            return f"{x / f:.{digits}g} {p}{unit}".strip()
    return f"{x:.{digits}g} {unit}".strip()


E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2, 10.0]


def e12_up(v: float) -> float:
    """Nearest E12 standard value that is >= v."""
    if v <= 0:
        return v
    d = math.floor(math.log10(v))
    base = v / 10 ** d
    for e in E12:
        if e >= base - 1e-9:
            return e * 10 ** d
    return 10 ** (d + 1)


def e12_down(v: float) -> float:
    """Nearest E12 standard value that is <= v."""
    if v <= 0:
        return v
    d = math.floor(math.log10(v))
    base = v / 10 ** d
    return max(e for e in [0.82] + E12 if e <= base + 1e-9) * 10 ** d if base >= 1 else v


def fmt_table(header: list[str], rows: list[list], mark: int | None = None) -> list[str]:
    cells = [[str(c) for c in header]] + [[str(c) for c in r] for r in rows]
    w = [max(len(r[i]) for r in cells) for i in range(len(header))]
    line = lambda r: " │ ".join(c.center(w[i]) for i, c in enumerate(r))
    out = [line(cells[0]), "─┼─".join("─" * x for x in w)]
    for i, r in enumerate(cells[1:]):
        out.append(line(r) + ("  ◄" if mark == i else ""))
    return out


def need(v: dict, *keys):
    for k in keys:
        if v.get(k) is None:
            raise ValueError(f"field '{k}' is required for this mode")


# ------------------------------------------------------------------ registry
@dataclass
class Field:
    key: str
    label: str
    default: str = ""
    kind: str = "num"                 # num | text | choice
    options: object = None            # list, or {parent_value: list}
    parent: str | None = None
    optional: bool = False


def N(key, label, default="", optional=False):
    return Field(key, label, str(default), "num", optional=optional)


def T(key, label, default=""):
    return Field(key, label, str(default), "text")


def C(key, label, options, default=None, parent=None):
    if default is None:
        default = options[0] if isinstance(options, list) else ""
    return Field(key, label, default, "choice", options, parent)


@dataclass
class Result:
    rows: list = field(default_factory=list)       # [(label, value)]
    formulas: list = field(default_factory=list)   # highlighted formulas
    steps: list = field(default_factory=list)      # calculation steps (text lines)
    plot: dict | None = None


def series(label, x, y, kind="line"):
    return {"label": label, "x": list(map(float, x)), "y": list(map(float, y)), "kind": kind}


@dataclass
class Calc:
    key: str
    category: str
    name: str
    icon: str
    desc: str
    fields: list
    run: Callable[[dict], Result]


REGISTRY: list[Calc] = []


def calc(category, name, icon, desc, fields):
    def deco(fn):
        key = re.sub(r"\W+", "_", name.lower()).strip("_")
        REGISTRY.append(Calc(key, category, name, icon, desc, fields, fn))
        return fn
    return deco


def get(key: str) -> Calc:
    return next(c for c in REGISTRY if c.key == key)


def in_category(cat: str) -> list[Calc]:
    return [c for c in REGISTRY if c.category == cat]


def search(q: str) -> list[Calc]:
    q = q.lower().strip()
    if not q:
        return []
    return [c for c in REGISTRY if q in f"{c.name} {c.desc} {c.category}".lower()]


def collect(c: Calc, raw: dict) -> dict:
    out = {}
    for f in c.fields:
        txt = str(raw.get(f.key, "")).strip()
        if f.kind == "num":
            if txt == "":
                if f.optional:
                    out[f.key] = None
                    continue
                raise ValueError(f"'{f.label}' is required")
            try:
                out[f.key] = parse(txt)
            except ValueError:
                raise ValueError(f"'{f.label}': invalid number '{txt}'  (examples: 4.7k, 100n, 2.2e-3)")
        else:
            out[f.key] = txt
    return out


def execute(c: Calc, raw: dict) -> Result:
    vals = collect(c, raw)
    try:
        return c.run(vals)
    except ZeroDivisionError:
        raise ValueError("division by zero - check that the inputs are non-zero")
    except OverflowError:
        raise ValueError("numeric overflow - value too large")
