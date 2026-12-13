# FLEETFLOW: Transport Management and Automated Billing System
## MCA First-Year DBMS Project Report

---

### Team Division

| Role | Responsibilities | Member Name | Roll Number |
|---|---|---|---|
| **Member 1** | Database design, ER diagram, MySQL schema, SQL queries, Normalization | *[Student Name 1]* | *[Roll No. 1]* |
| **Member 2** | Flask backend, REST APIs, CRUD operations, MySQL integration | *[Student Name 2]* | *[Roll No. 2]* |
| **Member 3** | Frontend HTML/CSS/JS, Dashboard, Forms, UI/UX | *[Student Name 3]* | *[Roll No. 3]* |
| **Member 4** | ReportLab PDF invoices, OpenPyXL Excel export, Pytest suite, Integration | *[Student Name 4]* | *[Roll No. 4]* |

---

## 1. Introduction
FleetFlow is a centralized web-based Transport Management and Automated Billing System built with **Python Flask**, **SQLAlchemy**, **MySQL 8+**, **ReportLab**, **OpenPyXL**, and **Chart.js**. It replaces error-prone manual Excel workflows with a normalized relational database and automated billing pipeline.

## 2. Problem Statement
Transport operators using disconnected Excel sheets face duplicated party/vehicle data, manual calculation errors (`Quantity × Rate`), slow party-wise/month-wise filtering, duplicate or missing invoices, and no centralized audit trail.

## 3. Existing System
The existing manual workflow requires entering loads into Excel, manually filtering by party, copying rows to separate billing sheets, calculating totals by hand, and formatting invoices individually.

## 4. Proposed System
FleetFlow centralizes all records in MySQL, provides dropdown-driven dispatch entry with automatic `Quantity × Rate` calculation (enforced both in the UI and via a MySQL `STORED` generated column), enforces one-to-one load-to-invoice integrity, and automates PDF invoice and Excel report generation.

## 5. Objectives
1. Eliminate data redundancy through 3NF database normalization.
2. Automate transportation amount calculation and prevent negative inputs.
3. Provide real-time party-wise, vehicle-wise, month-wise, and date-range filtering.
4. Prevent duplicate invoices per transportation load.
5. Generate downloadable PDF invoices and formatted Excel reports.

## 6. Hardware Requirements
- Processor: Dual-core 2.0 GHz or higher
- RAM: 4 GB minimum (8 GB recommended)
- Storage: 500 MB free disk space

## 7. Software Requirements
- OS: Windows 10/11, Linux, or macOS
- Python 3.11+ (verified on Python 3.15.0)
- MySQL Server 8.0+
- Libraries: Flask 3.1.0, Flask-SQLAlchemy 3.1.1, SQLAlchemy 2.0.38, PyMySQL 1.1.1, ReportLab 4.3.1, OpenPyXL 3.1.5, pytest 8.3.5
- Browser: Modern Chromium/Edge/Firefox

## 8. System Architecture
FleetFlow follows a layered MVC/Service architecture:
- **Presentation Layer**: Jinja2 HTML5 templates, CSS3 design system, Vanilla JS (`fetch`), Chart.js.
- **Application / API Layer**: Modular Flask Blueprints (`parties`, `vehicles`, `transport`, `invoices`, `reports`, `dashboard`, `pages`).
- **Service Layer**: `invoice_service.py`, `report_service.py`, `export_service.py`, and `validators.py`.
- **Data Layer**: SQLAlchemy ORM models mapped to MySQL 8+ InnoDB tables (`parties`, `vehicles`, `transport_entries`, `invoices`).

## 9. Database Design
Detailed in [`docs/database_design.md`](database_design.md).

## 10. ER Diagram
Included in [`database/er_diagram.md`](../database/er_diagram.md) and [`docs/database_design.md`](database_design.md).

## 11. Table Structures
Four core tables: `parties`, `vehicles`, `transport_entries`, `invoices`.

## 12. Primary and Foreign Keys
- PKs: `party_id`, `vehicle_id`, `entry_id`, `invoice_id`.
- FKs: `transport_entries.party_id -> parties.party_id`, `transport_entries.vehicle_id -> vehicles.vehicle_id`, `invoices.entry_id -> transport_entries.entry_id` (`UNIQUE`).

## 13. Normalization
Achieves **1NF**, **2NF**, and **3NF** by isolating party and vehicle master attributes from transactional load records.

## 14. SQL Commands and Queries
Complete executable script in [`database/fleetflow.sql`](../database/fleetflow.sql) and explained in [`docs/sql_documentation.md`](sql_documentation.md).

## 15. Application Modules
- `app/models/` — ORM models
- `app/routes/` — REST API & page routes
- `app/services/` — Billing, SQL reporting, PDF & Excel export
- `app/utils/` — Server-side input validation
- `app/templates/` & `app/static/` — Responsive web UI

## 16. Screenshots
*(Capture screenshots from the running application at `http://127.0.0.1:5000` after connecting MySQL and executing `database/fleetflow.sql`.)*

## 17. Testing and Test Results
Executed `.\venv\Scripts\python.exe -m pytest -v` against MySQL 8.0.46:
- **25 passed in 3.47s** (0 failed, 0 skipped) — covering unit validation, automatic `quantity × rate` calculation, MySQL `GENERATED ALWAYS AS ... STORED` column persistence, party/vehicle/transport/invoice CRUD on `fleetflow_test`, safe-delete foreign key restrictions, duplicate-invoice prevention, ReportLab PDF generation, OpenPyXL Excel export, SQL reports, and all 7 Flask frontend pages.

## 18. Limitations
- Version 1 intentionally omits GST tax slab calculations, payment/receipt tracking, Proof of Delivery (POD) file uploads, and user authentication.
- Live MySQL execution requires a running MySQL 8+ instance configured in `.env`.

## 19. Future Enhancements
- GST (CGST/SGST/IGST) calculation and e-Way bill integration.
- Payment status tracking and party ledger balances.
- POD document uploads and role-based user authentication.

## 20. Conclusion
FleetFlow demonstrates how relational DBMS design, SQL constraints, views, transactions, and a modular Flask web stack can replace fragmented spreadsheet workflows with an accurate, auditable transport billing system.
