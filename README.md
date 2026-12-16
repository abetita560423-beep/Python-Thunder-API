# Farsight: Fast Food Restaurant Sales Analytics

FastAPI CRUD API backed by MySQL, with data processing powered by `pandas` and `numpy`, and live chart generation powered by `seaborn` and `matplotlib.pyplot`.

## Files Included
- `schema.sql` — Creates the `farsight_db` database and `sales` table.
- `db.py` — MySQL CRUD helper functions using `mysql-connector-python`.
- `analytics.py` — Data processing (`pandas`, `numpy`) and bar chart generation (`seaborn`, `matplotlib.pyplot`).
- `main.py` — FastAPI application exposing CRUD, JSON report, and PNG chart endpoints.
- `sample_records.json` — Sample fast food sale records for testing CRUD and reports.

## 1. Set Up the MySQL Database
Start MySQL (e.g., via XAMPP Control Panel), then run `schema.sql`:

```powershell
mysql -u root -p < schema.sql
```

Or import/run `schema.sql` in phpMyAdmin / MySQL Workbench.

## 2. Configure Database Connection (Optional)
`db.py` reads credentials from environment variables (defaults work out of the box with XAMPP):
- `DB_HOST` (default: `127.0.0.1`)
- `DB_PORT` (default: `3306`)
- `DB_USER` (default: `root`)
- `DB_PASSWORD` (default: empty string)
- `DB_NAME` (default: `farsight_db`)

## 3. Install Packages and Run the API
```powershell
py -m pip install fastapi uvicorn mysql-connector-python numpy pandas matplotlib seaborn
py -m uvicorn main:app --reload
```

Open Swagger UI at: `http://127.0.0.1:8000/docs`

## 4. API Endpoints
| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/sales` | Create a new sale record (`201 Created`) |
| `GET` | `/sales` | List all sale records (`200 OK`) |
| `GET` | `/sales/{id}` | Get one sale record by ID (`200 OK` / `404 Not Found`) |
| `PUT` | `/sales/{id}` | Update an existing sale record (`200 OK` / `404 Not Found`) |
| `DELETE` | `/sales/{id}` | Delete a sale record (`200 OK` / `404 Not Found`) |
| `GET` | `/reports/sales-summary` | JSON analytics report (`pandas` + `numpy`) |
| `GET` | `/reports/sales-chart` | Live PNG bar chart (`seaborn` + `matplotlib.pyplot`) |

## 5. Thunder Client Demo Walkthrough
1. **Create sample records (`POST /sales`)**: Add the 4 items from `sample_records.json`.
2. **List & Read (`GET /sales`, `GET /sales/1`)**: Verify records are stored in MySQL.
3. **Validation & Error Handling**:
   - `POST /sales` with `"quantity_sold": -5` → `422 Unprocessable Content`
   - `GET /sales/999` → `404 Not Found`
4. **Run Report & Chart (Before Update)**:
   - `GET /reports/sales-summary` → Best seller: **Crispy Fries (60)**, Lowest seller: **Iced Tea (12)**.
   - `GET /reports/sales-chart` → View the Seaborn bar chart (Green = Best, Red = Lowest).
5. **Update & Rerun (`PUT /sales/4`)**:
   - Update **Iced Tea** `quantity_sold` from `12` to `80`.
   - Rerun `GET /reports/sales-summary` and `GET /reports/sales-chart` → **Iced Tea (80)** is now the **best-selling** product, and **Fried Chicken Meal (30)** becomes the **lowest-selling** product!
6. **Delete (`DELETE /sales/4`)**: Confirm `{"deleted": 1}` and `404` on subsequent `GET /sales/4`.
