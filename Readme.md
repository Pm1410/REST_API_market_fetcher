# 📡 Market Data Fetcher

A lightweight data pipeline that fetches live OHLCV (candlestick) data from the Binance public REST API every 60 seconds and stores it persistently in a PostgreSQL database — no API key required.

---

## 🗂️ Project Structure

```
├── fetcher.py         # Core pipeline: fetch → parse → store loop
├── db.py              # PostgreSQL connection handler
├── schema.sql         # Database table definition
└── requirements.txt   # Python dependencies
```

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| **Python 3** | Core programming language |
| **requests** | Makes HTTP GET calls to the Binance REST API |
| **psycopg2-binary** | PostgreSQL adapter for Python |
| **python-dotenv** | Loads DB credentials securely from a `.env` file |
| **PostgreSQL** | Persistent storage for all fetched market data |
| **time** | `time.sleep(60)` drives the 60-second polling loop |

---

## ⚙️ Setup & Installation

### 1. Install dependencies

```bash
pip install requests psycopg2-binary python-dotenv
```

### 2. Create the database table

```bash
psql -U <your_user> -d <your_db> -f schema.sql
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
DB_NAME=your_database_name
DB_USER=your_username
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

### 4. Run the fetcher

```bash
python fetcher.py
```

The pipeline will start immediately and insert a new row every 60 seconds.

---

## 🌐 API Endpoint

**Base URL:**
```
https://api.binance.com/api/v3/klines
```

**Full request URL (example):**
```
https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1m&limit=1
```

**Parameters:**

| Parameter | Value | Description |
|---|---|---|
| `symbol` | `BTCUSDT` | Trading pair to fetch |
| `interval` | `1m` | Candlestick timeframe (1 minute) |
| `limit` | `1` | Only fetch the latest candle |

**No API key is required.** Binance klines are publicly accessible.

**Raw API response (one candle):**
```json
[
  [
    1716800400000,   // [0] Open time (Unix ms)
    "67850.12",      // [1] Open price
    "67910.45",      // [2] High price
    "67800.00",      // [3] Low price
    "67895.30",      // [4] Close price
    "123.456",       // [5] Volume
    1716800459999,   // [6] Close time (Unix ms)
    ...              // remaining fields unused
  ]
]
```

---

## 🗃️ Database Schema

```sql
CREATE TABLE IF NOT EXISTS market_data (
    id          SERIAL PRIMARY KEY,
    symbol      VARCHAR(20),
    interval    VARCHAR(10),

    open_price  DOUBLE PRECISION,
    high_price  DOUBLE PRECISION,
    low_price   DOUBLE PRECISION,
    close_price DOUBLE PRECISION,

    volume      DOUBLE PRECISION,

    open_time   BIGINT,       -- Unix timestamp in milliseconds
    close_time  BIGINT,       -- Unix timestamp in milliseconds

    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 📦 Sample Stored Data

| id | symbol | interval | open_price | high_price | low_price | close_price | volume | created_at |
|---|---|---|---|---|---|---|---|---|
| 1 | BTCUSDT | 1m | 67850.12 | 67910.45 | 67800.00 | 67895.30 | 123.456 | 2025-05-16 10:00:00 |
| 2 | BTCUSDT | 1m | 67895.30 | 67950.00 | 67880.10 | 67920.75 | 98.210 | 2025-05-16 10:01:00 |
| 3 | BTCUSDT | 1m | 67920.75 | 67935.00 | 67870.00 | 67888.40 | 110.330 | 2025-05-16 10:02:00 |

---

## 🔄 How the Pipeline Works

```
Every 60 seconds:
  ┌─────────────────────┐
  │  Binance REST API   │  GET /api/v3/klines?symbol=BTCUSDT&interval=1m&limit=1
  └────────┬────────────┘
           │ JSON response
           ▼
  ┌─────────────────────┐
  │   Parse candle[0]   │  Extract open, high, low, close, volume, timestamps
  └────────┬────────────┘
           │ Python dict
           ▼
  ┌─────────────────────┐
  │  INSERT into        │  market_data table in PostgreSQL
  │  PostgreSQL         │
  └────────┬────────────┘
           │
           ▼
  [INSERTED] BTCUSDT | Close: 67895.30 | Volume: 123.456
```

---

## 📋 Console Output Example

```
Database connected successfully
Data Updated
[INSERTED] BTCUSDT | Close: 67895.30 | Volume: 123.456
Database connected successfully
Data Updated
[INSERTED] BTCUSDT | Close: 67920.75 | Volume: 98.210
```

---

## 🐛 Known Issues

- **Typo in function name:** `insrert_into_db` should be `insert_into_db`.
- **`tabulate` is imported but never used** in `fetcher.py` — can be removed.
- **`open_time` and `close_time`** are stored as raw Unix milliseconds (bigint). Converting them to a proper `TIMESTAMPTZ` column would make querying by time much easier.
- **`print(os.getenv("DB_PASSWORD"))`** in `db.py` logs your password to the console — remove before sharing or deploying.

---

## 🎤 Questions an Interviewer Might Ask

**Q1. Why did you use the Binance klines endpoint specifically?**

It's a public endpoint that requires no authentication and returns standardized OHLCV data in a consistent array format. The `limit=1` parameter ensures we always fetch only the most recent completed candle, making it lightweight and fast for a polling pipeline.

---

**Q2. Why `time.sleep(60)` instead of a scheduler like APScheduler or Celery?**

For a simple, single-script pipeline `time.sleep()` is the right choice — zero dependencies, easy to understand, and impossible to misconfigure. A scheduler adds value when you need multiple jobs, retry logic, distributed workers, or a web dashboard. For this scope, `sleep` is perfectly sufficient and more beginner-friendly.

---

**Q3. Why is `open_time` stored as `BIGINT` instead of a `TIMESTAMP`?**

Binance returns timestamps as Unix milliseconds (e.g. `1716800400000`). Storing the raw value preserves the original data exactly. The trade-off is that date-range queries become less readable. A better design would add a converted `TIMESTAMPTZ` column alongside it so you get both precision and queryability.

---

**Q4. What happens if the Binance API goes down or returns an error?**

The `fetch_market_data` function checks `response.status_code != 200` and returns `None`. The `main()` loop checks `if data:` before inserting, so a failed fetch is skipped silently. The outer `try/except` in `main()` also catches any unexpected exceptions and prints them without crashing the loop — the pipeline self-recovers on the next tick.

---

**Q5. How would you scale this if you wanted to track 50 symbols instead of one?**

A few approaches: (1) loop over a list of symbols inside `main()` and insert one row per symbol per tick; (2) use `threading` or `asyncio` with `aiohttp` to fetch all symbols concurrently rather than sequentially; (3) switch to the Binance WebSocket streams API, which pushes data in real time and is far more efficient than polling for many symbols at once.

---

## 📌 Notes

- Credentials are never hardcoded — always loaded from `.env`.
- Add `.env` to `.gitignore` before pushing to GitHub.
- To change the symbol or interval, edit `SYMBOL` and `INTERVAL` at the top of `fetcher.py`.
