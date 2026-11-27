# Publish ElectroCalcPro as a website (Streamlit Community Cloud)

This project now includes `streamlit_app.py`, a browser interface that reuses the existing 48 registered calculator functions. The original Windows desktop interface (`app.py`) is retained.

## 1. Upload the updated files to GitHub

In the `ank00716/ElectroCalcPro` repository, upload/commit these files from this folder:

- `streamlit_app.py` (new web interface)
- `requirements.txt` (updated with Streamlit)
- all existing `.py` modules: `core.py`, `engine.py`, `basic.py`, `analog.py`, `digital.py`, `signals.py`, `storage.py`

Keep the Python files together in the repository root. Do not upload `__pycache__`.

## 2. Deploy

1. Sign in at https://share.streamlit.io/ using GitHub.
2. Click **Create app** / **New app**.
3. Select repository: `ank00716/ElectroCalcPro`.
4. Select branch: `main`.
5. Set **Main file path** to `streamlit_app.py` (not `app.py`).
6. Click **Deploy**.

Streamlit will install packages from `requirements.txt`. When deployment finishes, it will show a public `*.streamlit.app` URL.

## Notes

- GitHub Pages does not execute Python code. Streamlit Community Cloud runs this Python application.
- `run_electrocalc.bat` is for running the original desktop app on Windows; it is not used for the hosted website.
- The original `app.py` is intentionally kept unchanged as the desktop version.
