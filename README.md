# ElectroCalc Pro – Electronic Engineering Toolkit

Run (Windows 10/11, Python 3.10+):

    pip install -r requirements.txt
    python app.py            (or double-click run_electrocalc.bat)

Files
- core.py      backend: SI parsing (4.7k, 100n), engineering format, calculator registry
- basic.py     A. Basic electrical + B. Passive components
- analog.py    C. Semiconductors + D. 555 timer + E. Op-amps
- signals.py   F. Signal generator + H. Unit converter
- digital.py   G. Digital electronics (converters, gates, truth tables, Boolean/Quine-McCluskey)
- engine.py    registers all calculators
- storage.py   settings (JSON) + history (SQLite) in %APPDATA%\ElectroCalcPro
- app.py       frontend (CustomTkinter dashboard, sidebar, pages, Matplotlib plots)

Add a calculator: decorate a function with @calc(category, name, icon, description, [fields]) in any
module and return Result(rows, formulas, steps, plot). The UI builds the form and result panel automatically.

Build .exe:  pip install pyinstaller  &&  pyinstaller --noconsole --onefile --collect-all customtkinter app.py
