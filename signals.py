"""Categories F & H: signal generator / waveform visualizer and unit converter."""
import math
import numpy as np
from scipy import signal as sg
from core import calc, N, C, Result, series, eng

F_, H_ = "Signal Generator", "Unit Converter"


@calc(F_, "Signal Generator", "〰", "Sine, square, triangle, sawtooth and DC waveforms",
      [C("wave", "Waveform", ["Sine", "Square", "Triangular", "Sawtooth", "DC"]),
       N("amp", "Amplitude (V)", "5"), N("f", "Frequency (Hz)", "1k"), N("ph", "Phase (degrees)", "0"),
       N("dur", "Time duration (s)", "5m"), N("n", "Sampling points", "1000"), N("off", "DC offset (V)", "0")])
def _gen(v):
    n = int(v["n"])
    if n < 2 or n > 200000:
        raise ValueError("sampling points must be between 2 and 200000")
    if v["dur"] <= 0 or v["f"] < 0:
        raise ValueError("duration must be positive and frequency cannot be negative")
    t = np.linspace(0, v["dur"], n); ph = math.radians(v["ph"]); arg = 2 * math.pi * v["f"] * t + ph; w = v["wave"]
    y = {"Sine": lambda: np.sin(arg), "Square": lambda: sg.square(arg), "Triangular": lambda: sg.sawtooth(arg, 0.5),
         "Sawtooth": lambda: sg.sawtooth(arg), "DC": lambda: np.ones_like(t)}[w]() * v["amp"] + v["off"]
    f = 0 if w == "DC" else v["f"]
    rows = [("Maximum value", eng(y.max(), "V")), ("Minimum value", eng(y.min(), "V")),
            ("Peak-to-peak voltage", eng(y.max() - y.min(), "V")), ("Frequency", eng(f, "Hz")),
            ("Time period", eng(1 / f, "s") if f else "∞ (DC)"), ("Average (DC) value", eng(float(y.mean()), "V")),
            ("RMS value", eng(float(np.sqrt(np.mean(y ** 2))), "V")), ("Samples / cycle", f"{n / (v['dur'] * f):.1f}" if f else "-")]
    steps = {"Sine": "y(t) = A·sin(2πft + φ) + offset", "Square": "y(t) = A·sgn(sin(2πft + φ)) + offset",
             "Triangular": "Triangle wave, peak ±A, 50 % symmetry", "Sawtooth": "Ramp from −A to +A each period", "DC": "y(t) = A (constant)"}[w]
    warn = ["⚠ Fewer than ~10 samples per cycle – waveform may look distorted (aliasing)."] if f and n / (v["dur"] * f) < 10 else []
    return Result(rows, ["Vpp = Vmax − Vmin", "T = 1 / f", "Vrms(sine) = A / √2"],
                  [steps, f"Samples: {n}, Δt = {v['dur'] / (n - 1):.4g} s"] + warn,
                  {"title": f"{w} wave", "xlabel": "Time (s)", "ylabel": "Voltage (V)", "series": [series(w, t, y)]})


# --------------------------------------------------------------- unit converter
UNITS = {
    "Voltage": {"µV": 1e-6, "mV": 1e-3, "V": 1, "kV": 1e3, "MV": 1e6},
    "Current": {"nA": 1e-9, "µA": 1e-6, "mA": 1e-3, "A": 1, "kA": 1e3},
    "Resistance": {"mΩ": 1e-3, "Ω": 1, "kΩ": 1e3, "MΩ": 1e6, "GΩ": 1e9},
    "Capacitance": {"pF": 1e-12, "nF": 1e-9, "µF": 1e-6, "mF": 1e-3, "F": 1},
    "Inductance": {"nH": 1e-9, "µH": 1e-6, "mH": 1e-3, "H": 1},
    "Frequency": {"Hz": 1, "kHz": 1e3, "MHz": 1e6, "GHz": 1e9, "rpm": 1 / 60},
    "Power": {"µW": 1e-6, "mW": 1e-3, "W": 1, "kW": 1e3, "MW": 1e6, "hp": 745.699872},
    "Energy": {"mJ": 1e-3, "J": 1, "kJ": 1e3, "Wh": 3600, "kWh": 3.6e6, "cal": 4.184, "eV": 1.602176634e-19},
    "Time": {"ns": 1e-9, "µs": 1e-6, "ms": 1e-3, "s": 1, "min": 60, "h": 3600, "day": 86400},
}
_UL = {k: list(u) for k, u in UNITS.items()}


@calc(H_, "Engineering Unit Converter", "🔁", "Voltage, current, R, C, L, frequency, power, energy, time",
      [C("cat", "Quantity", list(UNITS), "Voltage"), N("val", "Value", "4700"),
       C("src", "From unit", _UL, "mV", parent="cat"), C("dst", "To unit", _UL, "V", parent="cat")])
def _conv(v):
    tab = UNITS[v["cat"]]
    if v["src"] not in tab or v["dst"] not in tab:
        raise ValueError("choose units that belong to the selected quantity")
    base = v["val"] * tab[v["src"]]; out = base / tab[v["dst"]]
    rows = [(f"{v['val']:g} {v['src']}", f"{out:.10g} {v['dst']}")] + [(u, f"{base / f:.8g}") for u, f in tab.items() if u not in (v["dst"],)]
    return Result(rows, [f"value(to) = value(from) × factor(from) / factor(to)"],
                  [f"{v['val']:g} {v['src']} × {tab[v['src']]:g} = {base:.10g} (base unit)", f"{base:.10g} / {tab[v['dst']]:g} = {out:.10g} {v['dst']}"])
