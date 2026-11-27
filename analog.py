"""Categories C, D, E: semiconductors, 555 timer, operational amplifiers."""
import math
import numpy as np
from core import calc, N, T, C, Result, series, eng, plist, need, e12_up, e12_down

S, TM, OP = "Semiconductors", "555 Timer", "Op-Amp"


# ============================================================ C. SEMICONDUCTORS
@calc(S, "LED Series Resistor", "💡", "Resistor value for an LED from a supply",
      [N("vs", "Supply voltage Vs (V)", "5"), N("vf", "LED forward voltage Vf (V)", "2"),
       N("i", "LED current If (A)", "20m")])
def _led(v):
    if v["vs"] <= v["vf"]:
        raise ValueError("supply voltage must be larger than the LED forward voltage")
    r = (v["vs"] - v["vf"]) / v["i"]; std = e12_up(r)
    i_std = (v["vs"] - v["vf"]) / std
    return Result([("Required resistor", eng(r, "Ω")), ("Nearest standard (E12, safe side)", eng(std, "Ω")),
                   ("Actual current with standard value", eng(i_std, "A")),
                   ("Resistor power", eng(i_std ** 2 * std, "W")), ("LED power", eng(v["vf"] * i_std, "W"))],
                  ["R = (Vs − Vf) / If", "P(R) = If² × R"],
                  [f"R = ({v['vs']:g} − {v['vf']:g}) / {v['i']:g} = {r:.5g} Ω", f"Choose {eng(std, 'Ω')} (next E12 value up)"])


@calc(S, "Zener Diode Resistor", "🟥", "Series resistor for a Zener shunt regulator",
      [N("vin", "Input voltage Vin (V)", "12"), N("vz", "Zener voltage Vz (V)", "5.1"),
       N("il", "Load current IL (A)", "20m"), N("izm", "Minimum Zener current Iz (A)", "5m")])
def _zener(v):
    if v["vin"] <= v["vz"]:
        raise ValueError("Vin must be larger than Vz")
    rs = (v["vin"] - v["vz"]) / (v["il"] + v["izm"]); izmax = (v["vin"] - v["vz"]) / rs
    return Result([("Series resistor Rs", eng(rs, "Ω")), ("Nearest standard (E12, lower)", eng(e12_down(rs), "Ω")),
                   ("Rs power", eng((v["vin"] - v["vz"]) ** 2 / rs, "W")),
                   ("Zener current (no load)", eng(izmax, "A")), ("Zener power (no load)", eng(izmax * v["vz"], "W"))],
                  ["Rs = (Vin − Vz) / (IL + Iz)", "Iz(max) = (Vin − Vz)/Rs"],
                  [f"Rs = ({v['vin']:g} − {v['vz']:g}) / ({v['il']:g} + {v['izm']:g}) = {rs:.5g} Ω"])


@calc(S, "Diode Current", "▶|", "Diode current: constant-drop or Shockley equation",
      [C("mode", "Model", ["Resistor + diode (constant drop)", "Shockley equation"]), N("vs", "Supply Vs (V)", "5"),
       N("vd", "Diode voltage Vd (V)", "0.7"), N("r", "Series resistor R (Ω)", "330"),
       N("is", "Saturation current Is (A)", "1e-12"), N("n", "Ideality factor n", "1"), N("t", "Temperature (°C)", "27")])
def _diode(v):
    vt = 1.380649e-23 * (v["t"] + 273.15) / 1.602176634e-19
    if v["mode"].startswith("Resistor"):
        i = (v["vs"] - v["vd"]) / v["r"]
        return Result([("Diode current", eng(i, "A")), ("Resistor power", eng(i * i * v["r"], "W"))],
                      ["I = (Vs − Vd) / R"], [f"I = ({v['vs']:g} − {v['vd']:g}) / {v['r']:g} = {i:.5g} A"])
    i = v["is"] * (math.exp(v["vd"] / (v["n"] * vt)) - 1)
    vds = np.linspace(0, 0.9, 200)
    return Result([("Thermal voltage Vt", eng(vt, "V")), ("Diode current", eng(i, "A"))],
                  ["Id = Is (e^(Vd / nVt) − 1)", "Vt = kT / q"],
                  [f"Vt = kT/q = {vt * 1000:.4g} mV", f"Id = {v['is']:g} × (e^({v['vd']:g}/({v['n']:g}×{vt:.4g})) − 1) = {i:.5g} A"],
                  {"title": "Diode I-V curve", "xlabel": "Vd (V)", "ylabel": "Id (A)", "logy": True,
                   "series": [series("Id", vds, v["is"] * (np.exp(vds / (v["n"] * vt)) - 1)), series("Operating point", [v["vd"]], [max(i, 1e-30)], "point")]})


@calc(S, "BJT Current Gain", "🔻", "β, α, Ic, Ib, Ie (give any two of Ic, Ib, β)",
      [N("ic", "Collector current Ic (A)", "10m", True), N("ib", "Base current Ib (A)", "100u", True),
       N("beta", "Current gain β (hFE)", "", True)])
def _bjt(v):
    ic, ib, b = v["ic"], v["ib"], v["beta"]
    if sum(x is not None for x in (ic, ib, b)) != 2:
        raise ValueError("fill exactly TWO of Ic, Ib and β")
    if b is None:
        b = ic / ib; s = [f"β = Ic / Ib = {ic:g} / {ib:g} = {b:.5g}"]
    elif ib is None:
        ib = ic / b; s = [f"Ib = Ic / β = {ib:.5g} A"]
    else:
        ic = b * ib; s = [f"Ic = β × Ib = {ic:.5g} A"]
    ie = ic + ib; a = b / (b + 1)
    s += [f"Ie = Ic + Ib = {ie:.5g} A", f"α = β / (β + 1) = {a:.5g}"]
    return Result([("β (hFE)", f"{b:.5g}"), ("α", f"{a:.5g}"), ("Ic", eng(ic, "A")), ("Ib", eng(ib, "A")), ("Ie", eng(ie, "A"))],
                  ["β = Ic / Ib", "α = Ic / Ie = β / (β+1)", "Ie = Ic + Ib"], s)


@calc(S, "Transistor Bias", "🎚", "Voltage-divider bias: Q-point and load line",
      [N("vcc", "Vcc (V)", "12"), N("r1", "R1 (Ω)", "47k"), N("r2", "R2 (Ω)", "10k"), N("rc", "Rc (Ω)", "2.2k"),
       N("re", "Re (Ω)", "1k"), N("beta", "β", "100"), N("vbe", "Vbe (V)", "0.7")])
def _bias(v):
    vth = v["vcc"] * v["r2"] / (v["r1"] + v["r2"]); rth = v["r1"] * v["r2"] / (v["r1"] + v["r2"])
    ib = (vth - v["vbe"]) / (rth + (v["beta"] + 1) * v["re"])
    ic = v["beta"] * ib; ie = ic + ib; vce = v["vcc"] - ic * v["rc"] - ie * v["re"]
    region = "Active ✔" if vce > 0.2 and ib > 0 else "Saturation / cut-off ✘ – adjust resistors"
    isat = v["vcc"] / (v["rc"] + v["re"])
    return Result([("Thevenin Vth", eng(vth, "V")), ("Thevenin Rth", eng(rth, "Ω")), ("Ib", eng(ib, "A")),
                   ("Ic (Q-point)", eng(ic, "A")), ("Vce (Q-point)", eng(vce, "V")), ("Region", region)],
                  ["Vth = Vcc·R2/(R1+R2)", "Ib = (Vth − Vbe) / (Rth + (β+1)Re)", "Ic = β·Ib", "Vce = Vcc − Ic·Rc − Ie·Re"],
                  [f"Vth = {vth:.4g} V,  Rth = {rth:.5g} Ω", f"Ib = ({vth:.4g} − {v['vbe']:g}) / ({rth:.5g} + {(v['beta'] + 1) * v['re']:.5g}) = {ib:.4g} A",
                   f"Ic = {ic:.4g} A", f"Vce = {vce:.4g} V"],
                  {"title": "DC load line", "xlabel": "Vce (V)", "ylabel": "Ic (A)",
                   "series": [series("Load line", [0, v["vcc"]], [isat, 0]), series("Q-point", [vce], [ic], "point")]})


@calc(S, "MOSFET Basic", "🔳", "N-MOSFET region, Id and gm with output curves",
      [N("vgs", "Vgs (V)", "3"), N("vth", "Threshold Vth (V)", "1.5"),
       N("k", "k = µnCox·W/L (A/V²)", "20m"), N("vds", "Vds (V)", "5")])
def _mos(v):
    vov = v["vgs"] - v["vth"]; k = v["k"]
    if vov <= 0:
        region, idv, gm = "Cut-off", 0.0, 0.0
        s = ["Vgs ≤ Vth → transistor is OFF, Id = 0"]
    elif v["vds"] < vov:
        region = "Triode (ohmic)"; idv = k * (vov * v["vds"] - v["vds"] ** 2 / 2); gm = k * v["vds"]
        s = [f"Vov = Vgs − Vth = {vov:g} V, Vds < Vov → triode", f"Id = k[Vov·Vds − Vds²/2] = {idv:.5g} A"]
    else:
        region = "Saturation"; idv = k / 2 * vov ** 2; gm = k * vov
        s = [f"Vov = Vgs − Vth = {vov:g} V, Vds ≥ Vov → saturation", f"Id = (k/2)·Vov² = {idv:.5g} A"]
    vd = np.linspace(0, max(v["vds"], 5) * 1.2, 200); sers = []
    for ov in (0.5, 1.0, 1.5, 2.0, 2.5):
        i = np.where(vd < ov, k * (ov * vd - vd ** 2 / 2), k / 2 * ov ** 2)
        sers.append(series(f"Vov = {ov:g} V", vd, i))
    sers.append(series("Operating point", [v["vds"]], [idv], "point"))
    return Result([("Region", region), ("Overdrive Vov", eng(max(vov, 0), "V")), ("Drain current Id", eng(idv, "A")),
                   ("Transconductance gm", eng(gm, "S"))],
                  ["Saturation: Id = (k/2)(Vgs − Vth)²", "Triode: Id = k[(Vgs − Vth)Vds − Vds²/2]", "gm = k·Vov"], s,
                  {"title": "MOSFET output characteristics", "xlabel": "Vds (V)", "ylabel": "Id (A)", "series": sers})


@calc(S, "Rectifier Output", "🔄", "Half-wave, centre-tap and bridge rectifier outputs",
      [C("kind", "Rectifier type", ["Half-wave", "Full-wave centre-tap", "Full-wave bridge"], "Full-wave bridge"),
       N("vrms", "Secondary Vrms (V) (per half for CT)", "12"), N("vd", "Diode drop Vd (V)", "0.7"),
       N("f", "Mains frequency (Hz)", "50")])
def _rect(v):
    vm = v["vrms"] * math.sqrt(2); k = v["kind"]
    if k == "Half-wave":
        vp = vm - v["vd"]; vdc = vp / math.pi; vr = vp / 2; rf = 1.21; eff = 40.6; piv = vm
    elif k.endswith("centre-tap"):
        vp = vm - v["vd"]; vdc = 2 * vp / math.pi; vr = vp / math.sqrt(2); rf = 0.482; eff = 81.2; piv = 2 * vm
    else:
        vp = vm - 2 * v["vd"]; vdc = 2 * vp / math.pi; vr = vp / math.sqrt(2); rf = 0.482; eff = 81.2; piv = vm
    t = np.linspace(0, 3 / v["f"], 600); vin = vm * np.sin(2 * math.pi * v["f"] * t)
    out = np.maximum(vin - v["vd"], 0) if k == "Half-wave" else (
        np.maximum(np.abs(vin) - v["vd"], 0) if k.endswith("centre-tap") else np.maximum(np.abs(vin) - 2 * v["vd"], 0))
    return Result([("Secondary peak Vm", eng(vm, "V")), ("Output peak Vp", eng(vp, "V")), ("Average DC output", eng(vdc, "V")),
                   ("RMS output", eng(vr, "V")), ("Ripple factor (no filter)", f"{rf}"), ("Max. efficiency", f"{eff}%"),
                   ("Diode PIV", eng(piv, "V"))],
                  ["Vm = √2 × Vrms", "Half-wave: Vdc = Vp/π   |   Full-wave: Vdc = 2Vp/π", "Ripple factor γ = √((Vrms/Vdc)² − 1)"],
                  [f"Vm = √2 × {v['vrms']:g} = {vm:.5g} V", f"Vp = Vm − {'2×' if 'bridge' in k else ''}Vd = {vp:.5g} V", f"Vdc = {vdc:.5g} V"],
                  {"title": f"{k} rectifier", "xlabel": "Time (s)", "ylabel": "Voltage (V)",
                   "series": [series("Input", t, vin), series("Output", t, out)]})


@calc(S, "Ripple Factor", "🌊", "Ripple of a capacitor-filtered rectifier",
      [C("kind", "Rectifier", ["Half-wave", "Full-wave"], "Full-wave"), N("vp", "Peak output Vp (V)", "15"),
       N("rl", "Load RL (Ω)", "150"), N("c", "Filter capacitor C (F)", "1000u"), N("f", "Mains frequency (Hz)", "50")])
def _ripple(v):
    fr = v["f"] if v["kind"] == "Half-wave" else 2 * v["f"]
    idc = v["vp"] / v["rl"]; vr = idc / (fr * v["c"]); vdc = v["vp"] - vr / 2
    vrms = vr / (2 * math.sqrt(3)); g = vrms / vdc
    return Result([("Ripple frequency", eng(fr, "Hz")), ("Load current ≈", eng(idc, "A")), ("Ripple voltage (p-p)", eng(vr, "V")),
                   ("DC output", eng(vdc, "V")), ("Ripple RMS", eng(vrms, "V")), ("Ripple factor γ", f"{g:.4g}  ({g * 100:.3g}%)")],
                  ["Vr(pp) = Idc / (f_r · C)", "Vdc = Vp − Vr/2", "γ = Vr(rms) / Vdc = Vr / (2√3 · Vdc)"],
                  [f"Idc ≈ Vp / RL = {idc:.4g} A", f"Vr(pp) = {idc:.4g} / ({fr:g} × {v['c']:g}) = {vr:.4g} V", f"γ = {g:.4g}"])


@calc(S, "Voltage Regulator", "🔧", "LM317 output voltage and linear regulator dissipation",
      [C("mode", "Mode", ["LM317 output voltage", "Linear regulator dissipation"]), N("r1", "LM317 R1 (Ω)", "240"),
       N("r2", "LM317 R2 (Ω)", "720"), N("vin", "Input voltage Vin (V)", "12"), N("vout", "Output voltage Vout (V)", "5"),
       N("il", "Load current (A)", "500m"), N("vdo", "Dropout voltage (V)", "2")])
def _reg(v):
    if v["mode"].startswith("LM317"):
        vo = 1.25 * (1 + v["r2"] / v["r1"]) + 50e-6 * v["r2"]
        return Result([("Output voltage", eng(vo, "V")), ("Min. input voltage", eng(vo + 3, "V"))],
                      ["Vout = 1.25 × (1 + R2/R1) + Iadj × R2   (Iadj ≈ 50 µA)"],
                      [f"Vout = 1.25 × (1 + {v['r2']:g}/{v['r1']:g}) + 50µ × {v['r2']:g} = {vo:.4g} V"])
    pd = (v["vin"] - v["vout"]) * v["il"]; eff = v["vout"] / v["vin"] * 100
    return Result([("Power dissipated", eng(pd, "W")), ("Efficiency", f"{eff:.4g}%"),
                   ("Dropout OK?", "Yes ✔" if v["vin"] >= v["vout"] + v["vdo"] else f"No – need Vin ≥ {v['vout'] + v['vdo']:g} V"),
                   ("Heat-sink needed?", "Yes (P > 1 W)" if pd > 1 else "Probably not")],
                  ["Pd = (Vin − Vout) × Iload", "η = Vout / Vin × 100 %"],
                  [f"Pd = ({v['vin']:g} − {v['vout']:g}) × {v['il']:g} = {pd:.4g} W"])


# ================================================================ D. 555 TIMER
def _pulse(th, tl, cycles=3):
    xs, ys, t = [], [], 0.0
    for _ in range(cycles):
        xs += [t, t, t + th, t + th]; ys += [0, 1, 1, 0]; t += th + tl
    xs.append(t); ys.append(0)
    return xs, ys


def _astable(r1, r2, c):
    th = 0.693 * (r1 + r2) * c; tl = 0.693 * r2 * c; T_ = th + tl
    return th, tl, T_, 1 / T_, (th / T_) * 100


@calc(TM, "555 Astable", "🔁", "Free-running oscillator: f, T, duty cycle",
      [N("r1", "R1 (Ω)", "1k"), N("r2", "R2 (Ω)", "10k"), N("c", "C (F)", "10u"), N("vcc", "Vcc (V)", "5")])
def _ast(v):
    th, tl, T_, f, d = _astable(v["r1"], v["r2"], v["c"]); xs, ys = _pulse(th, tl)
    return Result([("Frequency", eng(f, "Hz")), ("Period T", eng(T_, "s")), ("HIGH time", eng(th, "s")),
                   ("LOW time", eng(tl, "s")), ("Duty cycle", f"{d:.4g}%")],
                  ["f = 1.44 / ((R1 + 2R2)·C)", "t_high = 0.693 (R1 + R2) C", "t_low = 0.693 R2 C", "D = (R1+R2)/(R1+2R2) × 100%"],
                  [f"t_high = 0.693 × ({v['r1']:g} + {v['r2']:g}) × {v['c']:g} = {th:.5g} s", f"t_low = 0.693 × {v['r2']:g} × {v['c']:g} = {tl:.5g} s",
                   f"T = t_high + t_low = {T_:.5g} s", f"f = 1 / T = {f:.5g} Hz", f"D = {th:.5g} / {T_:.5g} = {d:.4g} %"],
                  {"title": "555 astable output", "xlabel": "Time (s)", "ylabel": "Output (× Vcc)",
                   "series": [series("Output", xs, [y * v["vcc"] for y in ys])]})


@calc(TM, "555 Monostable", "☝", "One-shot pulse width T = 1.1·R·C",
      [N("r", "R (Ω)", "100k"), N("c", "C (F)", "10u"), N("vcc", "Vcc (V)", "5")])
def _mono(v):
    t = 1.1 * v["r"] * v["c"]
    return Result([("Pulse width T", eng(t, "s")), ("Max. trigger frequency ≈", eng(1 / (2 * t), "Hz"))],
                  ["T = 1.1 × R × C"], [f"T = 1.1 × {v['r']:g} × {v['c']:g} = {t:.5g} s"],
                  {"title": "555 monostable output", "xlabel": "Time (s)", "ylabel": "Voltage (V)",
                   "series": [series("Output", [-0.2 * t, 0, 0, t, t, 1.5 * t], [0, 0, v["vcc"], v["vcc"], 0, 0])]})


@calc(TM, "555 Frequency", "📶", "Output frequency of an astable 555",
      [N("r1", "R1 (Ω)", "1k"), N("r2", "R2 (Ω)", "10k"), N("c", "C (F)", "10u")])
def _freq(v):
    f = 1.44 / ((v["r1"] + 2 * v["r2"]) * v["c"])
    return Result([("Frequency", eng(f, "Hz"))], ["f = 1.44 / ((R1 + 2R2)·C)"],
                  [f"f = 1.44 / (({v['r1']:g} + 2×{v['r2']:g}) × {v['c']:g}) = {f:.5g} Hz"])


@calc(TM, "555 Time Period", "🕐", "HIGH time, LOW time and period of an astable 555",
      [N("r1", "R1 (Ω)", "1k"), N("r2", "R2 (Ω)", "10k"), N("c", "C (F)", "10u")])
def _per(v):
    th, tl, T_, f, d = _astable(v["r1"], v["r2"], v["c"])
    return Result([("Period T", eng(T_, "s")), ("HIGH time", eng(th, "s")), ("LOW time", eng(tl, "s"))],
                  ["T = 0.693 (R1 + 2R2) C"], [f"T = 0.693 × ({v['r1']:g} + 2×{v['r2']:g}) × {v['c']:g} = {T_:.5g} s"])


@calc(TM, "555 Duty Cycle", "📊", "Duty cycle of an astable 555 (and the diode-bypass option)",
      [N("r1", "R1 (Ω)", "1k"), N("r2", "R2 (Ω)", "10k")])
def _duty(v):
    d = (v["r1"] + v["r2"]) / (v["r1"] + 2 * v["r2"]) * 100
    return Result([("Duty cycle", f"{d:.4g}%"), ("Low-time fraction", f"{100 - d:.4g}%")],
                  ["D = (R1 + R2) / (R1 + 2R2) × 100 %"],
                  [f"D = ({v['r1']:g} + {v['r2']:g}) / ({v['r1']:g} + 2×{v['r2']:g}) × 100 = {d:.4g} %",
                   "Standard astable cannot go below 50 %; add a diode across R2 for D < 50 %."])


@calc(TM, "555 Component Designer", "🛠", "Find R1, R2 or R for a target frequency / pulse width",
      [C("mode", "Mode", ["Astable (f, duty, C → R1, R2)", "Monostable (T, C → R)"]), N("f", "Target frequency (Hz)", "1k"),
       N("d", "Target duty cycle (%) (>50)", "60"), N("c", "Chosen capacitor C (F)", "100n"), N("t", "Target pulse width T (s)", "1")])
def _design(v):
    if v["mode"].startswith("Monostable"):
        r = v["t"] / (1.1 * v["c"])
        return Result([("Required R", eng(r, "Ω")), ("Nearest E12", eng(e12_up(r), "Ω"))], ["R = T / (1.1 × C)"],
                      [f"R = {v['t']:g} / (1.1 × {v['c']:g}) = {r:.5g} Ω"])
    if not 50 < v["d"] < 100:
        raise ValueError("a standard astable 555 needs a duty cycle between 50 % and 100 %")
    T_ = 1 / v["f"]; th = v["d"] / 100 * T_; tl = T_ - th
    r2 = tl / (0.693 * v["c"]); r1 = th / (0.693 * v["c"]) - r2
    return Result([("R1", eng(r1, "Ω")), ("R2", eng(r2, "Ω")), ("R1 nearest E12", eng(e12_up(r1), "Ω")),
                   ("R2 nearest E12", eng(e12_up(r2), "Ω"))],
                  ["R2 = t_low / (0.693 C)", "R1 = t_high / (0.693 C) − R2"],
                  [f"T = 1/f = {T_:.5g} s", f"t_high = D·T = {th:.5g} s, t_low = {tl:.5g} s", f"R2 = {r2:.5g} Ω", f"R1 = {r1:.5g} Ω"])


# ================================================================== E. OP-AMP
def _opplot(title, vin_pk, gain, vsat):
    t = np.linspace(0, 2e-3, 400); vin = abs(vin_pk) * np.sin(2 * math.pi * 1000 * t)
    return {"title": title, "xlabel": "Time (ms)", "ylabel": "Voltage (V)",
            "series": [series("Vin (1 kHz)", t * 1e3, vin), series("Vout", t * 1e3, np.clip(gain * vin, -vsat, vsat))]}


def _opres(gain, vin, vsat):
    vo = gain * vin; sat = abs(vo) > vsat
    return [("Voltage gain Av", f"{gain:.5g}"), ("Gain in dB", f"{20 * math.log10(abs(gain)):.4g} dB" if gain else "-"),
            ("Output voltage", eng(max(-vsat, min(vsat, vo)), "V")), ("Saturated?", "Yes – output clipped!" if sat else "No")]


@calc(OP, "Inverting Amplifier", "⊖", "Av = −Rf/Rin",
      [N("rin", "Rin (Ω)", "10k"), N("rf", "Rf (Ω)", "47k"), N("vin", "Input Vin (V)", "0.5"), N("vsat", "Saturation ±Vsat (V)", "13")])
def _inv(v):
    g = -v["rf"] / v["rin"]
    return Result(_opres(g, v["vin"], v["vsat"]), ["Av = −Rf / Rin", "Vout = Av × Vin"],
                  [f"Av = −{v['rf']:g} / {v['rin']:g} = {g:.5g}", f"Vout = {g:.5g} × {v['vin']:g} = {g * v['vin']:.5g} V"],
                  _opplot("Inverting amplifier", v["vin"], g, v["vsat"]))


@calc(OP, "Non-Inverting Amplifier", "⊕", "Av = 1 + Rf/Rg",
      [N("rg", "Rg to ground (Ω)", "10k"), N("rf", "Rf feedback (Ω)", "47k"), N("vin", "Input Vin (V)", "0.5"), N("vsat", "Saturation ±Vsat (V)", "13")])
def _noninv(v):
    g = 1 + v["rf"] / v["rg"]
    return Result(_opres(g, v["vin"], v["vsat"]), ["Av = 1 + Rf / Rg", "Vout = Av × Vin"],
                  [f"Av = 1 + {v['rf']:g} / {v['rg']:g} = {g:.5g}", f"Vout = {g:.5g} × {v['vin']:g} = {g * v['vin']:.5g} V"],
                  _opplot("Non-inverting amplifier", v["vin"], g, v["vsat"]))


@calc(OP, "Voltage Follower", "①", "Unity-gain buffer: Vout = Vin",
      [N("vin", "Input Vin (V)", "2.5"), N("vsat", "Saturation ±Vsat (V)", "13")])
def _follow(v):
    return Result(_opres(1.0, v["vin"], v["vsat"]) + [("Input impedance", "Very high (≈ GΩ)"), ("Output impedance", "Very low (≈ 0 Ω)")],
                  ["Av = 1", "Vout = Vin"], ["Feedback connects the output directly to the inverting input → Vout = Vin"],
                  _opplot("Voltage follower", v["vin"], 1.0, v["vsat"]))


@calc(OP, "Summing Amplifier", "∑", "Vout = −Rf (V1/R1 + V2/R2 + …)",
      [T("vs", "Input voltages (comma separated)", "1, 2, 0.5"), T("rs", "Input resistors (same count)", "10k, 10k, 10k"),
       N("rf", "Feedback Rf (Ω)", "10k")])
def _sum(v):
    vs, rs = plist(v["vs"]), plist(v["rs"])
    if len(vs) != len(rs):
        raise ValueError("number of voltages and resistors must match")
    vo = -v["rf"] * sum(a / b for a, b in zip(vs, rs))
    terms = " + ".join(f"({a:g}/{b:g})" for a, b in zip(vs, rs))
    return Result([("Output voltage", eng(vo, "V"))], ["Vout = −Rf × (V1/R1 + V2/R2 + … + Vn/Rn)"],
                  [f"Vout = −{v['rf']:g} × [{terms}]", f"Vout = {vo:.5g} V"])


@calc(OP, "Difference Amplifier", "⊜", "Vout = V2·(R4/(R3+R4))(1+R2/R1) − V1·R2/R1",
      [N("v1", "V1 (to inverting) (V)", "1"), N("v2", "V2 (to non-inverting) (V)", "2"), N("r1", "R1 (Ω)", "10k"),
       N("r2", "R2 = Rf (Ω)", "47k"), N("r3", "R3 (Ω)", "10k"), N("r4", "R4 (Ω)", "47k")])
def _diff(v):
    vo = v["v2"] * v["r4"] / (v["r3"] + v["r4"]) * (1 + v["r2"] / v["r1"]) - v["v1"] * v["r2"] / v["r1"]
    matched = abs(v["r2"] / v["r1"] - v["r4"] / v["r3"]) < 1e-9
    rows = [("Output voltage", eng(vo, "V")), ("Resistors matched?", "Yes (R2/R1 = R4/R3)" if matched else "No – CMRR degraded")]
    if matched:
        rows.append(("Differential gain", f"{v['r2'] / v['r1']:.5g}"))
    return Result(rows, ["Vout = V2·R4/(R3+R4)·(1 + R2/R1) − V1·R2/R1", "Matched (R2/R1 = R4/R3): Vout = (R2/R1)(V2 − V1)"],
                  [f"Vout = {v['v2']:g}·{v['r4'] / (v['r3'] + v['r4']):.4g}·{1 + v['r2'] / v['r1']:.4g} − {v['v1']:g}·{v['r2'] / v['r1']:.4g}", f"Vout = {vo:.5g} V"])


@calc(OP, "Op-Amp Gain Designer", "📈", "Gain from resistors, or resistors from a gain",
      [C("top", "Topology", ["Inverting", "Non-inverting"]), N("r1", "Rin / Rg (Ω)", "10k"),
       N("rf", "Rf (Ω) – gives gain", "", True), N("g", "Desired gain |Av| (V/V)", "10", True),
       N("db", "Desired gain (dB)", "", True)])
def _gain(v):
    inv = v["top"] == "Inverting"
    if v["rf"] is not None:
        g = v["rf"] / v["r1"] if inv else 1 + v["rf"] / v["r1"]; rf = v["rf"]; s = [f"|Av| = {g:.5g}"]
    else:
        g = v["g"] if v["g"] is not None else (10 ** (v["db"] / 20) if v["db"] is not None else None)
        if g is None:
            raise ValueError("enter Rf, or a desired gain (V/V or dB)")
        if not inv and g < 1:
            raise ValueError("non-inverting gain cannot be below 1")
        rf = g * v["r1"] if inv else (g - 1) * v["r1"]
        s = [f"Rf = |Av| × Rin = {rf:.5g} Ω" if inv else f"Rf = (Av − 1) × Rg = {rf:.5g} Ω"]
    return Result([("Gain (V/V)", f"{'−' if inv else ''}{g:.5g}"), ("Gain (dB)", f"{20 * math.log10(g):.4g} dB"),
                   ("Rf", eng(rf, "Ω")), ("Rf nearest E12", eng(e12_up(rf), "Ω"))],
                  ["Inverting: Av = −Rf/Rin", "Non-inverting: Av = 1 + Rf/Rg", "Gain(dB) = 20·log₁₀|Av|"], s)
