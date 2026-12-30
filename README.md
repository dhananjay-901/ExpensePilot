# 💸 ExpensePilot

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)
![Tests](https://img.shields.io/badge/Tests-pytest-success)

An expense tracker with analytics, written in Python. It logs expenses into SQLite, **categorizes them automatically** and **draws monthly charts**. Use it from the browser, the terminal or over HTTP, and your entries **stay saved after a restart**.

**Jump to:** [Quick start](#-quick-start) · [How it works](#-how-it-works) · [Dashboard](#%EF%B8%8F-dashboard) · [CLI](#%EF%B8%8F-command-line) · [API](#-rest-api) · [Code tour](#-code-tour) · [Tests](#-tests) · [Troubleshooting](#-troubleshooting) · [Roadmap](#%EF%B8%8F-roadmap)

---

## 🚀 Quick start

You need [Python 3.10+](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads). SQLite comes with Python.

### Step 1: Download the project

```bash
git clone https://github.com/dhananjay-901/ExpensePilot.git
cd ExpensePilot/Old_Versions
```

> [!IMPORTANT]
> Run **every command below from `Old_Versions/`**. This is where v3 runs as a package.

### Step 2: Create a virtual environment and install the requirements

<details open>
<summary><b>🪟 Windows (PowerShell)</b></summary>

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r ExpensePilot_v3/requirements.txt
```

If PowerShell blocks the activation script, run this first, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

</details>

<details>
<summary><b>🪟 Windows (Command Prompt)</b></summary>

```bat
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r ExpensePilot_v3/requirements.txt
```

</details>

<details>
<summary><b>🍎 macOS / 🐧 Linux</b></summary>

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r ExpensePilot_v3/requirements.txt
```

</details>

This installs `fastapi`, `uvicorn`, `matplotlib`, `pytest` and `httpx`.

### Step 3: Start the server

```bash
python -m uvicorn ExpensePilot_v3.api:app --reload
```

Keep this terminal open. The server is ready when you see `Application startup complete`.

### Step 4: Open it in your browser 🎉

| Page | Address |
|---|---|
| 🖥️ Dashboard | <http://127.0.0.1:8000> |
| 📘 API docs | <http://127.0.0.1:8000/docs> |

Or open the dashboard from a **second terminal**:

| System | Command |
|---|---|
| Windows | `start http://127.0.0.1:8000` |
| macOS | `open http://127.0.0.1:8000` |
| Linux | `xdg-open http://127.0.0.1:8000` |

**To stop the server**, press `Ctrl + C` in its terminal.

### 🔁 Next time

Open a terminal in the folder where you cloned the project, then:

```bash
cd ExpensePilot/Old_Versions
# activate .venv with the command for your system from Step 2
python -m uvicorn ExpensePilot_v3.api:app --reload
```

> [!NOTE]
> The repository includes an `expenses.db` with some entries. For an empty tracker, delete `ExpensePilot_v3/expenses.db` before starting.

<details>
<summary><b>🌱 Want sample data?</b></summary>

<br>

Delete `ExpensePilot_v3/expenses.db` first, then run:

```bash
python -m ExpensePilot_v3.seed
python -m ExpensePilot_v3.cli report -m 2026-12
```

```text
Bills         ₹ 18,000.00  75.9%
Groceries     ₹  2,750.00  11.6%
Transport     ₹  1,500.00   6.3%
Food          ₹    820.00   3.5%
Entertainment ₹    649.00   2.7%
TOTAL         ₹ 23,719.00
```

Running `seed` again adds duplicates. The sample data covers October to December 2026.

</details>

---

## 🧭 How it works

The dashboard, CLI and API are front ends. The real logic sits underneath, so it is written once.

```mermaid
flowchart TD
    UI["🖥️ dashboard.html"] --> API["🌐 api.py"]
    CLI["⌨️ cli.py"] --> CORE["✅ core.py"]
    API --> CORE
    API --> AN["📊 analytics.py"]
    CLI --> AN
    API --> CH["📈 charts.py"]
    CLI --> CH
    CH --> AN
    CORE --> DB["🗄️ db.py"]
    AN --> DB
    DB --> SQL[("SQLite")]
```

Listing and deleting go straight from `api.py` and `cli.py` to `db.py`.

```text
ExpensePilot/
└── Old_Versions/
    └── ExpensePilot_v3/        # current runnable version
        ├── db.py               # store and fetch rows
        ├── core.py             # validate and categorize
        ├── analytics.py        # totals by category and month
        ├── charts.py           # totals to PNG images
        ├── cli.py              # terminal commands
        ├── api.py              # HTTP endpoints
        ├── dashboard.html      # web frontend
        ├── test_tracker.py     # tests
        ├── seed.py             # sample data
        ├── expenses.db         # saved entries
        └── requirements.txt
```

---

## 🖥️ Dashboard

| You can | How |
|---|---|
| 📅 Switch months | Use the **Viewing** month picker |
| ➕ Add an expense | Fill in amount, description and date. Leave category on **Auto-detect** or pick one |
| 📊 See where money went | Total, transaction count, top category, category chart and monthly trend |
| 🗑️ Delete an entry | Click **×** beside it |
| 🕘 See deleted entries | Click **Show history** |

---

## ⌨️ Command line

```bash
python -m ExpensePilot_v3.cli add 249.50 "lunch at cafe"
python -m ExpensePilot_v3.cli list
python -m ExpensePilot_v3.cli history
```

| Command | What it does | Options |
|---|---|---|
| `add <amount> <description>` | Log an expense | `-c` category, `-d YYYY-MM-DD` |
| `list` | Active expenses for a month | `-m YYYY-MM` |
| `report` | Category totals | `-m YYYY-MM` |
| `chart` | Save PNG charts into `charts/` | `-m YYYY-MM` |
| `delete <id>` | Archive an expense | |
| `history` | Active and archived expenses | `-m YYYY-MM` (default: all months) |

`list`, `report` and `chart` default to the current month.

---

## 🌐 REST API

Interactive docs: <http://127.0.0.1:8000/docs>

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Dashboard |
| `POST` | `/expenses` | Add an expense |
| `GET` | `/expenses?month=2026-12` | Active expenses (`month` optional) |
| `GET` | `/expenses/history` | Includes archived entries |
| `DELETE` | `/expenses/{id}` | Archive an expense |
| `GET` | `/reports/{month}` | Monthly summary |
| `GET` | `/charts/categories/{month}` | Category chart (PNG) |
| `GET` | `/charts/trend` | Trend chart (PNG) |

```bash
curl -X POST http://127.0.0.1:8000/expenses \
  -H 'Content-Type: application/json' \
  -d '{"amount":"120","description":"metro card recharge"}'
```

> [!WARNING]
> There is **no login**. Keep the app on your own machine.

---

## 🔍 Code tour

Click a section to open it.

<details>
<summary><b>🏷️ How are expenses categorized?</b></summary>

<br>

Whole words in the description are matched against keyword lists, so `business` does not match `bus`:

```python
words = set(re.findall(r"[a-z]+", description.lower()))
for category, keywords in KEYWORDS.items():
    if words & set(keywords):
        return category.lower()
return "other"
```

A category you choose yourself overrides this.

</details>

<details>
<summary><b>💰 Why is money stored as an integer?</b></summary>

<br>

Floats cannot store most decimals exactly, so ₹249.50 is saved as `24950` paise:

```python
value = Decimal(str(text).strip())
...
return int(value * 100)
```

</details>

<details>
<summary><b>🛡️ How is SQL injection prevented?</b></summary>

<br>

Values are sent separately from the SQL through `?` placeholders:

```python
curr = conn.execute(
    "INSERT INTO expenses (spent_on, amount, category, description) "
    "VALUES (?, ?, ?, ?)",
    (spent_on, amount, category, description),
)
```

</details>

<details>
<summary><b>💾 How do entries survive a restart?</b></summary>

<br>

```mermaid
flowchart LR
    A["➕ Add expense"] --> B[("ExpensePilot_v3/expenses.db")]
    B --> C["🔁 Restart the app"]
    C --> D["✅ Entries still there"]
    E["🗑️ Delete"] -. "marks as deleted" .-> B
```

**1. The database has a fixed location**, next to the code, so starting from a different folder does not open a different file:

```python
DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.db")
```

**2. Deleting keeps the record.** The entry leaves your totals and charts but stays in history:

```python
"UPDATE expenses SET deleted_at = CURRENT_TIMESTAMP "
"WHERE id = ? AND deleted_at IS NULL"
```

**3. Older databases are upgraded** without losing rows:

```python
columns = {row["name"] for row in conn.execute("PRAGMA table_info(expenses)")}
if "deleted_at" not in columns:
    conn.execute("ALTER TABLE expenses ADD COLUMN deleted_at TEXT")
```

To use a different database for the app or CLI, set the `EXPENSE_DB` environment variable.

</details>

---

## 🧪 Tests

```bash
python -m pytest -q --import-mode=importlib ExpensePilot_v3/test_tracker.py
```

Expected: `11 passed` (checked on Python 3.13). Tests use temporary databases, so your data is not touched.

---

## 🧯 Troubleshooting

| What you see | Fix |
|---|---|
| `attempted relative import with no known parent package` | Run from `Old_Versions/` using the commands above |
| `No module named 'ExpensePilot_v3'` | You are in the wrong folder. `cd` into `Old_Versions/` |
| `₹` shows as `?` or crashes on Windows | Run `set PYTHONUTF8=1` (PowerShell: `$env:PYTHONUTF8=1`) |
| Port 8000 already in use | Add `--port 8001` |

<details>
<summary><b>🕰️ Running v1 or v2</b></summary>

<br>

From `Old_Versions/`, replace `v3` with `v1` or `v2` in the `uvicorn` command. Only v2 has a dashboard; for v1 open `/docs`.

In these two versions the CLI defaults to `expense.db` while the API uses `expenses.db`. Pass `--db expenses.db` before the CLI command so both see the same entries.

</details>

---

## 🧬 Version history

| Version | What it added | Web dashboard | Where entries are saved | Delete |
|---|---|:---:|---|---|
| [v1](Old_Versions/ExpensePilot_v1) | SQLite tracker, CLI, API, charts | ❌ | Depends on the folder you start from | Permanent |
| [v2](Old_Versions/ExpensePilot_v2) | Interactive frontend | ✅ | Depends on the folder you start from | Permanent |
| [**v3** (current)](Old_Versions/ExpensePilot_v3) | Reliable saving and history | ✅ | One fixed `expenses.db` beside the code | Archived |

---

## 🗺️ Roadmap

- [x] Web dashboard (v2)
- [x] Entries saved in one place, with delete history (v3)
- [ ] `edit` command and `PUT /expenses/{id}` endpoint
- [ ] CSV export
- [ ] Monthly budget per category, marked on the chart
- [ ] Show months with no spending as zero in the trend chart
- [ ] Store keywords in a database table so users can edit them

---

**Author:** [dhananjay singh](https://github.com/dhananjay-901) · Licensed under [Apache 2.0](LICENSE)
