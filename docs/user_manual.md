# FleetFlow — User Manual

## 1. Starting the Application
1. Ensure MySQL Server is running and `database/fleetflow.sql` has been executed.
2. Verify `.env` contains valid `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, and `MYSQL_DATABASE=fleetflow`.
3. Run:
   ```powershell
   .\venv\Scripts\python.exe run.py
   ```
4. Open `http://127.0.0.1:5000` in your browser. The sidebar footer displays **MySQL Connected** when database connectivity is active.

## 2. Page-by-Page Guide
- **Dashboard (`/`)**: Displays live KPI cards (Total Parties, Total Vehicles, Total Transport Entries, Total Invoices, Total Transport Amount), Monthly Revenue bar chart, Top Parties doughnut chart, Recent Transport Entries, and Recent Invoices.
- **Party Management (`/parties`)**: Click **+ Add Party** to register a client, **View** to inspect party-wise load history, **Edit** to update details, or **Delete** (blocked automatically if transport entries exist).
- **Vehicle Management (`/vehicles`)**: Manage commercial vehicle numbers and types, view trip counts and revenue, and safely delete unused vehicles.
- **New Transport Entry (`/transport/new`)**: Select Party and Vehicle from MySQL-populated dropdowns, enter date, DC number, loading/unloading locations, quantity, and rate. The **Calculated Amount (`Quantity × Rate`)** updates live before saving.
- **Transport Records (`/transport`)**: Search across DC numbers/routes/parties, filter by Party, Vehicle, Month, or Date Range, sort columns, paginate, edit, delete, or click **Bill** to generate an invoice.
- **Invoice Management (`/invoices`)**: Select any transport entry to generate or open its unique invoice, inspect the formatted invoice sheet, **Print**, or **Download PDF**.
- **Reports & Export (`/reports`)**: View Party-wise Billing, Monthly Summary, and Vehicle-wise Utilization reports with filters, and click **Export to Excel (.xlsx)** to download a formatted spreadsheet.
