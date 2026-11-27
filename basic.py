"""Categories A & B: basic electrical and passive-component calculators."""
import math
import numpy as np
from core import (calc, N, T, C, Result, series, eng, plist, parse, need, e12_up)

A, B = "Basic Electrical", "Passive Components"


# =============================================================== A. BASIC
def _virp(V, I, R, P):
    g = {k: x for k, x in zip("VIRP", (V, I, R, P)) if x is not None}
    if len(g) != 2:
        raise ValueError("fill exactly TWO fields and leave the others blank")
    k = "".join(sorted(g))
    if k == "IV":
        V, I = g["V"], g["I"]; R = V / I; P = V * I
        s = [f"R = V / I = {V:g} / {I:g} = {R:g} Ω", f"P = V × I = {P:g} W"]
    elif k == "IR":
        I, R = g["I"], g["R"]; V = I * R; P = I * I * R
        s = [f"V = I × R = {I:g} × {R:g} = {V:g} V", f"P = I² × R = {P:g} W"]
    elif k == "RV":
        V, R = g["V"], g["R"]; I = V / R; P = V * V / R
        s = [f"I = V / R = {V:g} / {R:g} = {I:g} A", f"P = V² / R = {P:g} W"]
    elif k == "IP":
        I, P = g["I"], g["P"]; V = P / I; R = P / (I * I)
        s = [f"V = P / I = {P:g} / {I:g} = {V:g} V", f"R = P / I² = {R:g} Ω"]
    elif k == "PV":
        V, P = g["V"], g["P"]; I = P / V; R = V * V / P
        s = [f"I = P / V = {P:g} / {V:g} = {I:g} A", f"R = V² / P = {R:g} Ω"]
    else:  # PR
        P, R = g["P"], g["R"]; V = math.sqrt(P * R); I = math.sqrt(P / R)
        s = [f"V = √(P × R) = {V:g} V", f"I = √(P / R) = {I:g} A"]
    return V, I, R, P, s


def _virp_rows(V, I, R, P):
    return [("Voltage (V)", eng(V, "V")), ("Current (I)", eng(I, "A")),
            ("Resistance (R)", eng(R, "Ω")), ("Power (P)", eng(P, "W"))]


@calc(A, "Ohm's Law", "Ω", "Find V, I or R from any two values",
      [N("V", "Voltage V (V)", "12", True), N("I", "Current I (A)", "", True), N("R", "Resistance R (Ω)", "4.7k", True)])
def _ohm(v):
    V, I, R, P, s = _virp(v["V"], v["I"], v["R"], None)
    return Result(_virp_rows(V, I, R, P), ["V = I × R", "I = V / R", "R = V / I"], s)


@calc(A, "Electrical Power", "⚡", "P = V·I = I²R = V²/R (any two inputs)",
      [N("V", "Voltage V (V)", "230", True), N("I", "Current I (A)", "", True),
       N("R", "Resistance R (Ω)", "", True), N("P", "Power P (W)", "1000", True)])
def _power(v):
    V, I, R, P, s = _virp(v["V"], v["I"], v["R"], v["P"])
    return Result(_virp_rows(V, I, R, P), ["P = V × I", "P = I² × R", "P = V² / R"], s)


@calc(A, "Series Resistance", "➖", "Total resistance of resistors in series",
      [T("vals", "Resistors (comma separated)", "100, 220, 330, 4.7k")])
def _rs(v):
    r = plist(v["vals"]); t = sum(r)
    return Result([("Total resistance", eng(t, "Ω"))], ["Rt = R1 + R2 + R3 + … + Rn"],
                  ["Rt = " + " + ".join(eng(x, "Ω") for x in r), f"Rt = {eng(t, 'Ω')}"])


@calc(A, "Parallel Resistance", "∥", "Equivalent resistance of parallel resistors",
      [T("vals", "Resistors (comma separated)", "100, 220, 330")])
def _rp(v):
    r = plist(v["vals"])
    t = 0.0 if 0 in r else 1 / sum(1 / x for x in r)
    return Result([("Equivalent resistance", eng(t, "Ω"))], ["1/Rt = 1/R1 + 1/R2 + … + 1/Rn"],
                  ["1/Rt = " + " + ".join(f"1/{eng(x, 'Ω')}" for x in r), f"Rt = {eng(t, 'Ω')}"])


@calc(A, "Voltage Divider", "÷", "Output voltage of a resistive divider (with optional load)",
      [N("vin", "Input voltage Vin (V)", "12"), N("r1", "R1 top (Ω)", "10k"), N("r2", "R2 bottom (Ω)", "4.7k"),
       N("rl", "Load RL (Ω) – optional", "", True)])
def _vd(v):
    r2 = v["r2"] if v["rl"] is None else v["r2"] * v["rl"] / (v["r2"] + v["rl"])
    vo = v["vin"] * r2 / (v["r1"] + r2)
    s = ["Vout = Vin × R2 / (R1 + R2)"] if v["rl"] is None else \
        [f"R2' = R2 ∥ RL = {eng(r2, 'Ω')}", "Vout = Vin × R2' / (R1 + R2')"]
    s.append(f"Vout = {v['vin']:g} × {r2:g} / ({v['r1']:g} + {r2:g}) = {vo:.4g} V")
    cur = v["vin"] / (v["r1"] + r2)
    return Result([("Output voltage", eng(vo, "V")), ("Divider current", eng(cur, "A"))],
                  ["Vout = Vin × R2 / (R1 + R2)"], s)


@calc(A, "Current Divider", "⑂", "Branch currents of two parallel resistors",
      [N("it", "Total current It (A)", "100m"), N("r1", "R1 (Ω)", "100"), N("r2", "R2 (Ω)", "220")])
def _cd(v):
    i1 = v["it"] * v["r2"] / (v["r1"] + v["r2"]); i2 = v["it"] - i1
    return Result([("Current I1 (through R1)", eng(i1, "A")), ("Current I2 (through R2)", eng(i2, "A")),
                   ("Branch voltage", eng(i1 * v["r1"], "V"))],
                  ["I1 = It × R2 / (R1 + R2)", "I2 = It × R1 / (R1 + R2)"],
                  [f"I1 = {v['it']:g} × {v['r2']:g} / ({v['r1']:g} + {v['r2']:g}) = {i1:.4g} A",
                   f"I2 = It − I1 = {i2:.4g} A"])


@calc(A, "Electrical Energy", "🔋", "Energy (J, Wh, kWh) and optional cost",
      [N("p", "Power P (W)", "100"), N("t", "Time", "5"), C("tu", "Time unit", ["hours", "minutes", "seconds"]),
       N("rate", "Tariff per kWh – optional", "8", True)])
def _en(v):
    sec = v["t"] * {"hours": 3600, "minutes": 60, "seconds": 1}[v["tu"]]
    j = v["p"] * sec; kwh = j / 3.6e6
    rows = [("Energy", eng(j, "J")), ("Energy (Wh)", f"{kwh * 1000:.6g} Wh"), ("Energy (kWh)", f"{kwh:.6g} kWh")]
    if v["rate"] is not None:
        rows.append(("Cost", f"{kwh * v['rate']:.4g}"))
    return Result(rows, ["E = P × t", "1 kWh = 3.6 × 10⁶ J"],
                  [f"t = {sec:g} s", f"E = {v['p']:g} W × {sec:g} s = {j:g} J", f"E = {j:g} / 3.6e6 = {kwh:.6g} kWh"])


@calc(A, "Kirchhoff's Laws", "🔁", "KCL, KVL and a two-mesh network solver",
      [C("mode", "Mode", ["KCL (node currents)", "KVL (loop voltages)", "Two-mesh network"]),
       T("vals", "KCL/KVL values (comma sep., + in/rise, − out/drop)", "5m, -2m, -3m"),
       N("v1", "Mesh: V1 (V)", "10", True), N("v2", "Mesh: V2 (V)", "5", True), N("r1", "Mesh: R1 (Ω)", "100", True),
       N("r2", "Mesh: R2 (Ω)", "220", True), N("r3", "Mesh: R3 shared (Ω)", "330", True)])
def _kirch(v):
    if v["mode"].startswith("KCL"):
        x = plist(v["vals"]); t = sum(x)
        ok = abs(t) < 1e-9 * max(1, max(map(abs, x)))
        return Result([("Σ I", eng(t, "A")), ("KCL satisfied?", "Yes ✔" if ok else f"No – missing {eng(-t, 'A')}")],
                      ["Σ I(in) = Σ I(out)   →   Σ I = 0"], ["ΣI = " + " + ".join(eng(i, "A") for i in x)])
    if v["mode"].startswith("KVL"):
        x = plist(v["vals"]); t = sum(x)
        ok = abs(t) < 1e-9 * max(1, max(map(abs, x)))
        return Result([("Σ V", eng(t, "V")), ("KVL satisfied?", "Yes ✔" if ok else f"No – missing {eng(-t, 'V')}")],
                      ["Σ V (around a closed loop) = 0"], ["ΣV = " + " + ".join(eng(i, "V") for i in x)])
    need(v, "v1", "v2", "r1", "r2", "r3")
    r1, r2, r3 = v["r1"], v["r2"], v["r3"]
    Mx = np.array([[r1 + r3, -r3], [-r3, r2 + r3]]); b = np.array([v["v1"], -v["v2"]])
    i1, i2 = np.linalg.solve(Mx, b)
    return Result([("Mesh current I1", eng(i1, "A")), ("Mesh current I2", eng(i2, "A")),
                   ("Current in R3 (I1−I2)", eng(i1 - i2, "A")), ("Voltage across R3", eng((i1 - i2) * r3, "V"))],
                  ["(R1+R3)·I1 − R3·I2 = V1", "−R3·I1 + (R2+R3)·I2 = −V2"],
                  [f"({r1:g}+{r3:g})·I1 − {r3:g}·I2 = {v['v1']:g}", f"−{r3:g}·I1 + ({r2:g}+{r3:g})·I2 = {-v['v2']:g}",
                   "Solved with matrix inversion (numpy)", f"I1 = {i1:.5g} A,  I2 = {i2:.5g} A"])


# ========================================================== B. PASSIVES
DIG = {"Black": 0, "Brown": 1, "Red": 2, "Orange": 3, "Yellow": 4, "Green": 5,
       "Blue": 6, "Violet": 7, "Grey": 8, "White": 9}
MULT = {**DIG, "Gold": -1, "Silver": -2}
TOL = {"Brown": 1, "Red": 2, "Green": 0.5, "Blue": 0.25, "Violet": 0.1, "Grey": 0.05, "Gold": 5, "Silver": 10}
TC = {"Brown": 100, "Red": 50, "Orange": 15, "Yellow": 25, "Blue": 10, "Violet": 5}
SW = {"Black": "⚫", "Brown": "🟤", "Red": "🔴", "Orange": "🟠", "Yellow": "🟡", "Green": "🟢", "Blue": "🔵",
      "Violet": "🟣", "Grey": "🔘", "White": "⚪", "Gold": "🟨", "Silver": "⬜"}
INV_DIG = {v: k for k, v in DIG.items()}
INV_MULT = {v: k for k, v in MULT.items()}


@calc(B, "Resistor Colour Code", "🎨", "4, 5 and 6-band decoding and encoding",
      [C("mode", "Mode", ["Colours → Value", "Value → Colours"]), C("bands", "Number of bands", ["4", "5", "6"]),
       C("d1", "Band 1 (digit)", list(DIG), "Brown"), C("d2", "Band 2 (digit)", list(DIG), "Black"),
       C("d3", "Band 3 (digit, 5/6-band)", list(DIG), "Black"), C("mult", "Multiplier", list(MULT), "Red"),
       C("tol", "Tolerance", list(TOL), "Gold"), C("tc", "Temp. coefficient (6-band)", list(TC), "Brown"),
       N("rv", "Value → Colours: resistance (Ω)", "4.7k", True)])
def _rcc(v):
    n = int(v["bands"]); nd = 2 if n == 4 else 3
    if v["mode"].startswith("Colours"):
        ds = [v["d1"], v["d2"]] + ([v["d3"]] if nd == 3 else [])
        mant = int("".join(str(DIG[d]) for d in ds)); exp = MULT[v["mult"]]
        r = mant * 10 ** exp; tol = TOL[v["tol"]]
        names = ds + [v["mult"], v["tol"]] + ([v["tc"]] if n == 6 else [])
        rows = [("Colour bands", "  ".join(f"{SW[c]} {c}" for c in names)), ("Resistance", eng(r, "Ω")),
                ("Tolerance", f"±{tol}%"), ("Range", f"{eng(r * (1 - tol / 100), 'Ω')} … {eng(r * (1 + tol / 100), 'Ω')}")]
        if n == 6:
            rows.append(("Temp. coefficient", f"{TC[v['tc']]} ppm/°C"))
        return Result(rows, ["R = (digits) × 10^multiplier  ± tolerance"],
                      [f"Digits: {''.join(str(DIG[d]) for d in ds)}", f"Multiplier: ×10^{exp}", f"R = {mant} × 10^{exp} = {eng(r, 'Ω')}"])
    need(v, "rv")
    val = v["rv"]
    if val <= 0:
        raise ValueError("resistance must be positive")
    exp = math.floor(math.log10(val)) - (nd - 1); mant = round(val / 10 ** exp)
    if mant >= 10 ** nd:
        mant //= 10; exp += 1
    if exp < -2 or exp > 9:
        raise ValueError("value out of range for the colour code")
    digs = str(mant).zfill(nd)
    names = [INV_DIG[int(d)] for d in digs] + [INV_MULT[exp], v["tol"]] + ([v["tc"]] if n == 6 else [])
    return Result([("Colour bands", "  ".join(f"{SW[c]} {c}" for c in names)), ("Value", eng(mant * 10 ** exp, "Ω"))],
                  ["R = (digits) × 10^multiplier"], [f"{val:g} Ω = {digs} × 10^{exp}"])


CAP_TOL = {"B": "±0.1 pF", "C": "±0.25 pF", "D": "±0.5 pF", "F": "±1%", "G": "±2%", "J": "±5%",
           "K": "±10%", "M": "±20%", "Z": "−20% / +80%"}


@calc(B, "Capacitor Code", "🏷", "Decode '104', '473J', '4R7' or encode a value",
      [C("mode", "Mode", ["Code → Value", "Value → Code"]), T("code", "Code (e.g. 104, 473J, 4R7)", "104J"),
       N("val", "Value → Code: capacitance (F)", "100n", True)])
def _capcode(v):
    import re
    if v["mode"].startswith("Code"):
        m = re.fullmatch(r"(\d+R\d+|\d{2,3})([A-Z])?", v["code"].upper())
        if not m:
            raise ValueError("code format not recognised (use e.g. 104, 223K, 4R7)")
        c, t = m.groups()
        pf = float(c.replace("R", ".")) if "R" in c else (int(c) if len(c) == 2 else int(c[:2]) * 10 ** int(c[2]))
        rows = [("Capacitance", f"{pf:g} pF = {pf / 1e3:g} nF = {pf / 1e6:g} µF")]
        if t:
            rows.append(("Tolerance", CAP_TOL.get(t, "unknown letter")))
        return Result(rows, ["C(pF) = first two digits × 10^third digit"],
                      [f"Code {c}: digits {c[:2]}, multiplier 10^{c[2] if len(c) == 3 and 'R' not in c else 0}", f"C = {pf:g} pF"])
    need(v, "val")
    pf = v["val"] * 1e12
    if pf < 10:
        code = f"{pf:g}".replace(".", "R")
    else:
        e = math.floor(math.log10(pf)) - 1; mnt = round(pf / 10 ** e)
        if mnt == 100:
            mnt, e = 10, e + 1
        code = f"{mnt}{e}"
    return Result([("Capacitor code", code), ("Capacitance", eng(v["val"], "F"))],
                  ["Code = 2 significant digits + number of zeros"], [f"{pf:g} pF → {code}"])


def _combo(name, unit, sym):
    def run(v):
        x = plist(v["vals"]); ser_c = 1 / sum(1 / i for i in x); par_c = sum(x)
        if sym == "L":
            ser_c, par_c = par_c, ser_c
        s_lab = "Series"; p_lab = "Parallel"
        return Result([(f"{s_lab} total", eng(ser_c, unit)), (f"{p_lab} total", eng(par_c, unit))],
                      (["Series:   1/Ct = 1/C1 + 1/C2 + …", "Parallel: Ct = C1 + C2 + …"] if sym == "C" else
                       ["Series:   Lt = L1 + L2 + …", "Parallel: 1/Lt = 1/L1 + 1/L2 + …"]),
                      [f"Values: {', '.join(eng(i, unit) for i in x)}",
                       f"Series = {eng(ser_c, unit)}", f"Parallel = {eng(par_c, unit)}"])
    return run


calc(B, "Capacitors Series/Parallel", "▯▯", "Equivalent capacitance in series and parallel",
     [T("vals", "Capacitors (comma separated)", "10u, 22u, 47u")])(_combo("C", "F", "C"))
calc(B, "Inductors Series/Parallel", "🌀", "Equivalent inductance in series and parallel",
     [T("vals", "Inductors (comma separated)", "10m, 22m, 47m")])(_combo("L", "H", "L"))


@calc(B, "RC Time Constant", "⌛", "τ = RC, charging and discharging curves",
      [N("r", "Resistance R (Ω)", "10k"), N("c", "Capacitance C (F)", "100u"), N("vs", "Supply voltage Vs (V)", "5")])
def _rc(v):
    tau = v["r"] * v["c"]; t = np.linspace(0, 5 * tau, 300)
    return Result([("Time constant τ", eng(tau, "s")), ("Full charge ≈ 5τ", eng(5 * tau, "s")),
                   ("Cut-off frequency fc", eng(1 / (2 * math.pi * tau), "Hz")),
                   ("Vc at 1τ (63.2%)", eng(v["vs"] * 0.632, "V"))],
                  ["τ = R × C", "Vc(t) = Vs(1 − e^(−t/τ))", "Vc(t) = Vs · e^(−t/τ)"],
                  [f"τ = {v['r']:g} × {v['c']:g} = {tau:.4g} s", f"fc = 1 / (2πRC) = {1 / (2 * math.pi * tau):.4g} Hz"],
                  {"title": "RC charge / discharge", "xlabel": "Time (s)", "ylabel": "Voltage (V)",
                   "series": [series("Charging", t, v["vs"] * (1 - np.exp(-t / tau))),
                              series("Discharging", t, v["vs"] * np.exp(-t / tau))]})


@calc(B, "RL Time Constant", "⏳", "τ = L/R, current rise and decay",
      [N("r", "Resistance R (Ω)", "100"), N("l", "Inductance L (H)", "10m"), N("vs", "Supply voltage Vs (V)", "5")])
def _rl(v):
    tau = v["l"] / v["r"]; t = np.linspace(0, 5 * tau, 300); imax = v["vs"] / v["r"]
    return Result([("Time constant τ", eng(tau, "s")), ("Final current Vs/R", eng(imax, "A")),
                   ("Cut-off frequency fc", eng(v["r"] / (2 * math.pi * v["l"]), "Hz"))],
                  ["τ = L / R", "i(t) = (Vs/R)(1 − e^(−t/τ))", "i(t) = (Vs/R) · e^(−t/τ)"],
                  [f"τ = {v['l']:g} / {v['r']:g} = {tau:.4g} s"],
                  {"title": "RL current rise / decay", "xlabel": "Time (s)", "ylabel": "Current (A)",
                   "series": [series("Rise", t, imax * (1 - np.exp(-t / tau))), series("Decay", t, imax * np.exp(-t / tau))]})


@calc(B, "Capacitive Reactance", "∿C", "Xc = 1 / (2πfC)",
      [N("f", "Frequency f (Hz)", "1k"), N("c", "Capacitance C (F)", "100n")])
def _xc(v):
    xc = 1 / (2 * math.pi * v["f"] * v["c"]); f = np.logspace(1, 6, 200)
    return Result([("Reactance Xc", eng(xc, "Ω")), ("Angular frequency ω", f"{2 * math.pi * v['f']:.5g} rad/s")],
                  ["Xc = 1 / (2π f C)"], [f"Xc = 1 / (2π × {v['f']:g} × {v['c']:g}) = {xc:.5g} Ω"],
                  {"title": "Xc vs frequency", "xlabel": "Frequency (Hz)", "ylabel": "Xc (Ω)", "logx": True, "logy": True,
                   "series": [series("Xc", f, 1 / (2 * math.pi * f * v["c"]))]})


@calc(B, "Inductive Reactance", "∿L", "XL = 2πfL",
      [N("f", "Frequency f (Hz)", "1k"), N("l", "Inductance L (H)", "10m")])
def _xl(v):
    xl = 2 * math.pi * v["f"] * v["l"]; f = np.logspace(1, 6, 200)
    return Result([("Reactance XL", eng(xl, "Ω")), ("Angular frequency ω", f"{2 * math.pi * v['f']:.5g} rad/s")],
                  ["XL = 2π f L"], [f"XL = 2π × {v['f']:g} × {v['l']:g} = {xl:.5g} Ω"],
                  {"title": "XL vs frequency", "xlabel": "Frequency (Hz)", "ylabel": "XL (Ω)", "logx": True, "logy": True,
                   "series": [series("XL", f, 2 * math.pi * f * v["l"])]})


@calc(B, "RLC Resonance", "🔔", "Resonant frequency, Q factor and bandwidth (series RLC)",
      [N("r", "Resistance R (Ω)", "10"), N("l", "Inductance L (H)", "10m"), N("c", "Capacitance C (F)", "100n")])
def _res(v):
    f0 = 1 / (2 * math.pi * math.sqrt(v["l"] * v["c"])); q = math.sqrt(v["l"] / v["c"]) / v["r"]
    f = np.logspace(math.log10(f0) - 1, math.log10(f0) + 1, 500); w = 2 * math.pi * f
    z = np.abs(v["r"] + 1j * (w * v["l"] - 1 / (w * v["c"])))
    return Result([("Resonant frequency f₀", eng(f0, "Hz")), ("Quality factor Q", f"{q:.4g}"),
                   ("Bandwidth BW", eng(f0 / q, "Hz")), ("Impedance at f₀", eng(v["r"], "Ω"))],
                  ["f₀ = 1 / (2π√(LC))", "Q = (1/R)·√(L/C)", "BW = f₀ / Q"],
                  [f"f₀ = 1 / (2π√({v['l']:g} × {v['c']:g})) = {f0:.5g} Hz", f"Q = {q:.4g}",
                   f"BW = {f0:.5g} / {q:.4g} = {f0 / q:.5g} Hz"],
                  {"title": "Series RLC impedance", "xlabel": "Frequency (Hz)", "ylabel": "|Z| (Ω)", "logx": True, "logy": True,
                   "series": [series("|Z|", f, z), series("f₀", [f0], [v["r"]], "point")]})


@calc(B, "Impedance", "🧮", "Series or parallel R, L, C impedance (magnitude & phase)",
      [C("cfg", "Configuration", ["Series RLC", "Parallel RLC"]), N("f", "Frequency f (Hz)", "1k"),
       N("r", "Resistance R (Ω)", "100"), N("l", "Inductance L (H) – optional", "10m", True),
       N("c", "Capacitance C (F) – optional", "1u", True)])
def _imp(v):
    w = 2 * math.pi * v["f"]; r = v["r"]
    zl = 1j * w * v["l"] if v["l"] else None; zc = 1 / (1j * w * v["c"]) if v["c"] else None
    if v["cfg"].startswith("Series"):
        z = r + (zl or 0) + (zc or 0)
    else:
        y = 1 / r + (1 / zl if zl else 0) + (1 / zc if zc else 0); z = 1 / y
    ph = math.degrees(math.atan2(z.imag, z.real))
    rows = [("|Z|", eng(abs(z), "Ω")), ("Phase angle", f"{ph:.4g}°"),
            ("Rectangular form", f"{z.real:.4g} {'+' if z.imag >= 0 else '−'} j{abs(z.imag):.4g} Ω"),
            ("Nature", "Inductive" if ph > 0.01 else "Capacitive" if ph < -0.01 else "Resistive")]
    steps = [f"ω = 2πf = {w:.5g} rad/s"]
    if zl: steps.append(f"XL = ωL = {zl.imag:.5g} Ω")
    if zc: steps.append(f"XC = 1/(ωC) = {-zc.imag:.5g} Ω")
    steps.append(f"Z = {z.real:.5g} {'+' if z.imag >= 0 else '−'} j{abs(z.imag):.5g} Ω")
    return Result(rows, ["Series: Z = R + j(XL − XC)", "Parallel: 1/Z = 1/R + 1/(jXL) + jωC", "|Z| = √(Re² + Im²),  θ = atan(Im/Re)"], steps)
