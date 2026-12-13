# FleetFlow — SQL Command & Query Documentation

This document explains each major SQL command implemented in [`database/fleetflow.sql`](../database/fleetflow.sql).

---

## 1. DDL Commands (`CREATE DATABASE`, `USE`, `CREATE TABLE`)

### Syntax
```sql
CREATE DATABASE IF NOT EXISTS db_name;
USE db_name;
CREATE TABLE table_name (column_name DATA_TYPE CONSTRAINTS);
```
### FleetFlow Query
```sql
CREATE DATABASE IF NOT EXISTS fleetflow CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE fleetflow;

CREATE TABLE transport_entries (
    entry_id INT AUTO_INCREMENT,
    party_id INT NOT NULL,
    vehicle_id INT NOT NULL,
    transport_date DATE NOT NULL,
    dc_number VARCHAR(50),
    loading VARCHAR(150) NOT NULL,
    unloading VARCHAR(150) NOT NULL,
    quantity DECIMAL(12, 2) NOT NULL,
    rate DECIMAL(12, 2) NOT NULL,
    amount DECIMAL(12, 2) GENERATED ALWAYS AS (quantity * rate) STORED,
    CONSTRAINT pk_transport_entries PRIMARY KEY (entry_id),
    CONSTRAINT fk_transport_party FOREIGN KEY (party_id) REFERENCES parties(party_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_transport_vehicle FOREIGN KEY (vehicle_id) REFERENCES vehicles(vehicle_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_transport_quantity CHECK (quantity >= 0),
    CONSTRAINT chk_transport_rate CHECK (rate >= 0)
) ENGINE=InnoDB;
```
### Purpose & Expected Output
Creates the `fleetflow` database and `transport_entries` table with Primary Key, Foreign Keys, `CHECK` constraints, and a stored generated column `amount` that automatically computes `quantity * rate`.

---

## 2. DML Commands (`INSERT`, `SELECT`, `UPDATE`, `DELETE`)

### `INSERT`
```sql
INSERT INTO parties (party_name, address, gstin)
VALUES ('Apex Steel & Alloys Pvt. Ltd.', 'Plot 45, MIDC Industrial Area, Pune, Maharashtra', '27AABCA1234F1Z5');
```
**Purpose**: Inserts new party records; `party_id` is auto-incremented.

### `UPDATE`
```sql
UPDATE parties
SET address = 'Plot 45-B, MIDC Industrial Area, Chinchwad, Pune, Maharashtra'
WHERE party_id = 1;
```
**Purpose**: Modifies the address of Party ID 1 without affecting existing `transport_entries` (demonstrating 3NF).

### `DELETE`
```sql
DELETE FROM vehicles WHERE vehicle_number = 'MH-99-TEMP-0001';
```
**Purpose**: Safely deletes an unreferenced vehicle. Attempting to delete a referenced vehicle raises a Foreign Key `RESTRICT` error.

---

## 3. Filtering & Pattern Matching (`WHERE`, `BETWEEN`, `LIKE`, `ORDER BY`)

### `BETWEEN` (Date-Range Filter)
```sql
SELECT te.entry_id, te.transport_date, p.party_name, v.vehicle_number, te.amount
FROM transport_entries te
INNER JOIN parties p ON te.party_id = p.party_id
INNER JOIN vehicles v ON te.vehicle_id = v.vehicle_id
WHERE te.transport_date BETWEEN '2026-02-01' AND '2026-02-28'
ORDER BY te.transport_date ASC;
```
**Purpose**: Retrieves all February 2026 dispatches sorted chronologically.

### `LIKE` (Search)
```sql
SELECT party_id, party_name, gstin
FROM parties
WHERE party_name LIKE '%Steel%' OR address LIKE '%Pune%';
```
**Purpose**: Performs case-insensitive substring matching for party search.

---

## 4. Joins (`INNER JOIN`, `LEFT JOIN`)

### `INNER JOIN` (4-Table Invoice Details)
```sql
SELECT i.invoice_number, i.invoice_date, i.total_amount, p.party_name, v.vehicle_number, te.loading, te.unloading
FROM invoices i
INNER JOIN transport_entries te ON i.entry_id = te.entry_id
INNER JOIN parties p ON te.party_id = p.party_id
INNER JOIN vehicles v ON te.vehicle_id = v.vehicle_id
ORDER BY i.invoice_date DESC;
```
**Purpose**: Combines all four normalized tables to assemble complete invoice details.

### `LEFT JOIN` (Entries With Optional Invoice Status)
```sql
SELECT te.entry_id, te.transport_date, p.party_name, te.amount, i.invoice_number
FROM transport_entries te
INNER JOIN parties p ON te.party_id = p.party_id
LEFT JOIN invoices i ON te.entry_id = i.entry_id;
```
**Purpose**: Returns all transport entries, showing `NULL` for `invoice_number` when an entry has not yet been billed.

---

## 5. Aggregation & Grouping (`GROUP BY`, `HAVING`, `SUM`, `COUNT`, `AVG`, `MIN`, `MAX`)

### Party-wise Total Amount with `HAVING`
```sql
SELECT p.party_id, p.party_name, COUNT(te.entry_id) AS total_loads, SUM(te.amount) AS total_amount, AVG(te.amount) AS avg_load_amount
FROM parties p
LEFT JOIN transport_entries te ON p.party_id = te.party_id
GROUP BY p.party_id, p.party_name
HAVING SUM(te.amount) > 30000
ORDER BY total_amount DESC;
```
**Purpose**: Calculates each party's load count, total billing, and average load value, filtering to high-value parties (`> 30,000`).

### Overall Business Aggregates
```sql
SELECT COUNT(entry_id) AS total_loads, SUM(amount) AS total_business_amount,
       AVG(amount) AS average_load_amount, MIN(amount) AS minimum_load_amount, MAX(amount) AS maximum_load_amount
FROM transport_entries;
```
**Purpose**: Computes overall fleet KPIs in a single aggregate pass.

---

## 6. Views (`CREATE VIEW`)

```sql
CREATE VIEW vw_party_billing_summary AS
SELECT p.party_id, p.party_name, p.gstin, COUNT(te.entry_id) AS total_loads,
       COALESCE(SUM(te.quantity), 0) AS total_quantity, COALESCE(SUM(te.amount), 0) AS total_amount
FROM parties p
LEFT JOIN transport_entries te ON p.party_id = te.party_id
GROUP BY p.party_id, p.party_name, p.gstin;
```
**Purpose**: Provides a reusable virtual table for party-wise billing reports.

---

## 7. Transactions (`START TRANSACTION`, `COMMIT`, `ROLLBACK`)

```sql
START TRANSACTION;
INSERT INTO invoices (entry_id, invoice_number, invoice_date, total_amount)
SELECT entry_id, 'INV-2026-0007', '2026-02-16', amount
FROM transport_entries
WHERE entry_id = 7 AND NOT EXISTS (SELECT 1 FROM invoices WHERE entry_id = 7);
COMMIT;
```
**Purpose**: Ensures atomic invoice generation without duplicates, while `ROLLBACK` demonstrates undoing uncommitted changes safely.
