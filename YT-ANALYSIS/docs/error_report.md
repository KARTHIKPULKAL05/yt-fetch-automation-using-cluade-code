# Error Report – YouTube Automation Implementation

During the development of the YouTube‑AI‑tool discovery automation I encountered several errors. Below is a summary of each issue, its cause, and the steps taken to resolve it.

---

## 1. Import Errors – `ModuleNotFoundError`

**Symptom**
```
Traceback (most recent call last):
  File "tools/run_youtube_automation.py", line 23, in <module>
    from tools.yt_search_channels import search_channels
ModuleNotFoundError: No module named 'tools.yt_search_channels'
```

**Cause**
The script attempted to import helper modules using the fully‑qualified `tools.` package name, but the project root was not on `sys.path`. Python therefore could not locate the `tools` package.

**Fix**
* Added a `sys.path.append` block at the top of `run_youtube_automation.py` to prepend the project root directory to the import path.
* Adjusted the imports to use the package style (`from tools.yt_search_channels import ...`).
* Verified that `tools/__init__.py` exists (it now does, even if empty).

---

## 2. Keyword File Not Found – `FileNotFoundError`

**Symptom**
```
FileNotFoundError: Keyword file not found: /mnt/c/Users/HP/OneDrive/Desktop/git practise/config/keywords.txt
```

**Cause**
The code calculated the path to `config/keywords.txt` using `Path(__file__).parents[2]`, which went two levels up from `tools/` and landed outside the repository (the actual `config` directory lives one level up).

**Fix**
* Updated the path calculation to `Path(__file__).parents[1] / "config" / "keywords.txt"` – i.e., one level up from the `tools` directory.
* Created `config/keywords.txt` with the required keyword (`AI TOOLS`).

---

## 3. PDF Generation Unicode Error – `UnicodeEncodeError`

**Symptom**
```
UnicodeEncodeError: 'latin-1' codec can't encode character '\U0001f916' ...
```

**Cause**
`fpdf` defaults to Latin‑1 encoding. When a cell contained a Unicode character (e.g., an emoji), the library threw an error because it could not encode the character.

**Initial Attempt to Fix**
I tried to enable UTF‑8 support by calling `FPDF.__init__(encoding="utf-8")`, but the `FPDF` constructor does not accept an `encoding` argument, resulting in:
```
TypeError: FPDF.__init__() got an unexpected keyword argument 'encoding'
```

**Final Fix**
* Restored the default constructor (`super().__init__()`).
* In `write_rows_to_pdf`, each cell value is now encoded to Latin‑1 with `ignore` errors, then decoded back, effectively stripping any unsupported characters before they reach `fpdf`.
* Added a comment explaining why this step is required.

---

## 4. Remaining Minor Issues

* After fixing the PDF class, the script still raised the same `TypeError` because the custom `__init__` still passed `encoding`. The fix was to remove that argument entirely.
* Confirmed that the PDF now generates without errors and contains the data retrieved from the real YouTube Data API.

---

## How to Avoid These Errors in Future Development

1. **Module Imports** – Always ensure the project root is on `sys.path` when scripts are run directly. Using an explicit relative import (`from .yt_search_channels import …`) inside a package works if the script is executed as a module (`python -m tools.run_youtube_automation`).
2. **Path Calculations** – Use `Path(__file__).parents[n]` with the correct level, and consider printing the resolved path during debugging.
3. **FPDF Encoding** – `fpdf` only supports Latin‑1 out‑of‑the‑box. If you need full Unicode, switch to a library that supports UTF‑8 (e.g., `reportlab`) or pre‑process strings to remove unsupported characters, as done here.
4. **Error‑Handling Stubs** – When you replace stub implementations with real API calls, add try/except blocks around network calls to surface API‑specific errors (quota, auth, etc.) early.

---

**Next Steps**
* If you need full Unicode support in the PDF, replace `fpdf` with a UTF‑8‑compatible library.
* Add pagination to the YouTube API calls to process more than the default number of results.
* Implement proper logging and retry logic for robust production usage.
