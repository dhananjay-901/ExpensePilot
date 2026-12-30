# 💸 ExpensePilot

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)
![Tests](https://img.shields.io/badge/Tests-pytest-success)

An expense tracker with analytics, written in Python. It logs expenses into SQLite, **categorizes them automatically** and **draws monthly charts**. Use it from the terminal or over HTTP.

**Jump to:** [Quick start](#-quick-start) · [How it works](#-how-it-works) · [CLI](#-command-line) · [API](#-rest-api) · [Code tour](#-code-tour) · [Tests](#-tests) · [Troubleshooting](#-troubleshooting) · [Roadmap](#-roadmap)

---

## 🚀 Quick start

You need **Python 3.10+**. SQLite comes with Python, so there is no database to install.

**1. Clone and enter the project folder**

```bash
git clone https://github.com/dhananjay-901/ExpensePilot.git
cd ExpensePilot/ExpensePilot_v1
```

> [!IMPORTANT]
> The code lives in `ExpensePilot_v1/`. Run **every command below from inside that folder**.

**2. Create a virtual environment**

<details open>
<summary><b>macOS / Linux</b></summary>

```bash
python -m venv .venv
source .venv/bin/activate
```

</details>

<details>
<summary><b>Windows</b></summary>

```bat
python -m venv .venv
.venv\Scripts\activate
```

</details>

**3. Install, add sample data and see your first report**

```bash
pip install -r requirements.txt
python seed.py                                # run once, running again adds duplicates
python -m tracker.cli report -m 2026-12
```

On a fresh database you should see:

```text
Bills         ₹ 18,000.00  75.9%
Groceries     ₹  2,750.00  11.6%
Transport     ₹  1,500.00   6.3%
Food          ₹    820.00   3.5%
Entertainment ₹    649.00   2.7%
TOTAL         ₹ 23,719.00
```

---

## 🧭 How it works

The CLI and the API are thin front ends. All the real logic sits underneath, so it is written once.

```mermaid
flowchart TD
    CLI["⌨️ cli.py"] --> CORE["✅ core.py<br/>validate and categorize"]
    API["🌐 api.py"] --> CORE
    CLI --> AN["📊 analytics.py"]
    API --> AN
    CLI --> CH["📈 charts.py"]
    API --> CH
    CH --> AN
    CORE --> DB["🗄️ db.py"]
    AN --> DB
    DB --> SQL[("SQLite")]
```

Listing and deleting go straight from the CLI and API to `db.py`.

```text
ExpensePilot/
└── ExpensePilot_v1/
    ├── tracker/
    │   ├── __init__.py
    │   ├── db.py           # store and fetch rows
    │   ├── core.py         # validate and categorize
    │   ├── analytics.py    # totals by category and month
    │   ├── charts.py       # totals to PNG images
    │   ├── cli.py          # terminal commands
    │   └── api.py          # HTTP endpoints
    ├── tests/
    │   └── test_tracker.py
    ├── seed.py             # sample data
    └── requirements.txt
```

---

## ⌨️ Command line

```bash
python -m tracker.cli add 249.50 "lunch at cafe" -d 2026-12-29
python -m tracker.cli list -m 2026-12
python -m tracker.cli report -m 2026-12
python -m tracker.cli chart -m 2026-12
```

| Command | What it does | Options |
|---|---|---|
| `add <amount> <description>` | Log an expense | `-c` category, `-d` date (`YYYY-MM-DD`) |
| `list` | Show a month's expenses | `-m YYYY-MM` |
| `report` | Category totals and percentages | `-m YYYY-MM` |
| `chart` | Save PNG charts into `charts/` | `-m YYYY-MM` |
| `delete <id>` | Remove an expense | |

Dates and months default to today and the current month. The sample data covers October to December 2026, so pass `-m` to see it.

The data is stored in `expenses.db`. To use another file, set `EXPENSE_DB` or put `--db` **before** the command:

```bash
python -m tracker.cli --db personal.db add 120 "metro card"
```

---

## 🌐 REST API

```bash
uvicorn tracker.api:app --reload
```

👉 **Try it in your browser:** open <http://127.0.0.1:8000/docs> and click **Try it out** on any endpoint.

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/expenses` | Add an expense |
| `GET` | `/expenses?month=2026-12` | List expenses (`month` is optional) |
| `DELETE` | `/expenses/{id}` | Delete an expense |
| `GET` | `/reports/{month}` | Monthly summary |
| `GET` | `/charts/categories/{month}` | Category chart (PNG) |
| `GET` | `/charts/trend` | Monthly trend chart (PNG) |

Example request (macOS / Linux shell):

```bash
curl -X POST http://127.0.0.1:8000/expenses \
  -H 'Content-Type: application/json' \
  -d '{"amount":"120","description":"metro card recharge"}'
```

> [!WARNING]
> This API has **no login**. Keep it on your own machine, and add authentication before putting it online.

---

## 🔍 Code tour

Click a section to open it.

<details>
<summary><b>🏷️ How are expenses categorized?</b></summary>

<br>

Whole words in the description are matched against a keyword list:

```python
def categorize(description):
    """Pick a category by matching whole words; fall back to Other."""
    words = set(re.findall(r"[a-z]+", description.lower()))
    for category, keywords in KEYWORDS.items():
        if words & set(keywords):
            return category
    return "Other"
```

| Description | Category |
|---|---|
| `Uber to office` | Transport |
| `vegetables and milk` | Groceries |
| `netflix` | Entertainment |
| `business cards` | Other (`bus` does not match `business`) |

The first matching category wins, and a category you type yourself overrides it.

</details>

<details>
<summary><b>💰 Why is money stored as an integer?</b></summary>

<br>

Floats cannot store most decimals exactly (`0.1 + 0.2` is not `0.3`), so ₹249.50 is saved as `24950` paise.

```python
def to_paise(text):
    """'249.50' -> 24950. Rejects junk, zero, negatives and fractions of a paisa."""
    try:
        value = Decimal(str(text).strip())
    except InvalidOperation:
        raise ValueError(f"not a number: {text!r}")
    if not value.is_finite() or value <= 0 or value > Decimal("1000000000"):
        raise ValueError("amount must be between 0.01 and 1,000,000,000")
    if value != value.quantize(Decimal("0.01")):
        raise ValueError("amount can have at most 2 decimal places")
    return int(value * 100)
```

</details>

<details>
<summary><b>🛡️ How is SQL injection prevented?</b></summary>

<br>

User input is never built into the SQL text. The `?` placeholders send values separately:

```python
cur = conn.execute(
    "INSERT INTO expenses (spent_on, amount, category, description) "
    "VALUES (?, ?, ?, ?)",
    (spent_on, amount, category, description),
)
```

</details>

<details>
<summary><b>📊 How are the monthly totals calculated?</b></summary>

<br>

The database does the adding:

```python
rows = conn.execute(
    "SELECT category, SUM(amount) AS total FROM expenses "
    "WHERE substr(spent_on, 1, 7) = ? "
    "GROUP BY category ORDER BY total DESC, category",
    (month,),
)
```

</details>

<details>
<summary><b>📈 Why don't the charts use <code>pyplot</code>?</b></summary>

<br>

`pyplot` keeps shared global state, which causes trouble inside a web server. Creating a `Figure` directly avoids it:

```python
from matplotlib.figure import Figure

fig = Figure(figsize=(8, 4.5), layout="constrained")
ax = fig.subplots()
```

The chart functions return PNG bytes, so the CLI can save them and the API can send them.

</details>

---

## 🧪 Tests

```bash
python -m pytest -q
```

Expected result: `10 passed`. Tests use a temporary database, so your real data is never touched. A deprecation warning about `httpx` may appear and does not affect the result.

Tested with Python 3.13, matplotlib 3.11.2 and FastAPI 0.170.3.

---

## 🧯 Troubleshooting

| What you see | Fix |
|---|---|
| `No module named 'tracker'` | Run the command from `ExpensePilot_v1/`, and check that `tracker/__init__.py` exists |
| `No module named 'matplotlib'` | Activate `.venv`, then install the requirements again |
| `₹` crashes or shows as `?` on Windows | Run `set PYTHONUTF8=1` (PowerShell: `$env:PYTHONUTF8=1`) |
| `error: no expenses in ...` | Pass a month that has data, such as `-m 2026-12` |
| Port 8000 already in use | Add `--port 8001` to the `uvicorn` command |

---

## 🗺️ Roadmap

- [ ] Add more keywords and categories
- [ ] `edit` command and `PUT /expenses/{id}` endpoint
- [ ] CSV export
- [ ] Monthly budget per category, marked on the chart
- [ ] Show months with no spending as zero in the trend chart
- [ ] Store keywords in a database table so users can edit them

---

**Author:** [dhananjay singh](https://github.com/dhananjay-901)
