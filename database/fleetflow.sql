-- ============================================================================
-- FLEETFLOW: Transport Management and Automated Billing System
-- Complete MySQL 8+ Database Schema, Sample Data, Queries, Views & Transactions
-- ============================================================================

-- 1. CREATE DATABASE & 2. USE DATABASE
CREATE DATABASE IF NOT EXISTS fleetflow
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE fleetflow;

-- Drop existing objects in dependency order for clean re-execution
DROP VIEW IF EXISTS vw_invoice_details;
DROP VIEW IF EXISTS vw_party_billing_summary;
DROP VIEW IF EXISTS vw_transport_summary;

DROP TABLE IF EXISTS invoices;
DROP TABLE IF EXISTS transport_entries;
DROP TABLE IF EXISTS vehicles;
DROP TABLE IF EXISTS parties;

-- ============================================================================
-- 3. CREATE TABLES WITH CONSTRAINTS (PK, FK, UNIQUE, NOT NULL, CHECK)
-- ============================================================================

-- TABLE 1: parties
CREATE TABLE parties (
    party_id INT AUTO_INCREMENT,
    party_name VARCHAR(150) NOT NULL,
    address TEXT,
    gstin VARCHAR(20),
    CONSTRAINT pk_parties PRIMARY KEY (party_id),
    CONSTRAINT uq_parties_gstin UNIQUE (gstin)
) ENGINE=InnoDB;

-- TABLE 2: vehicles
CREATE TABLE vehicles (
    vehicle_id INT AUTO_INCREMENT,
    vehicle_number VARCHAR(20) NOT NULL,
    vehicle_type VARCHAR(50),
    CONSTRAINT pk_vehicles PRIMARY KEY (vehicle_id),
    CONSTRAINT uq_vehicles_number UNIQUE (vehicle_number)
) ENGINE=InnoDB;

-- TABLE 3: transport_entries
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
    CONSTRAINT fk_transport_party FOREIGN KEY (party_id)
        REFERENCES parties(party_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_transport_vehicle FOREIGN KEY (vehicle_id)
        REFERENCES vehicles(vehicle_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_transport_quantity CHECK (quantity >= 0),
    CONSTRAINT chk_transport_rate CHECK (rate >= 0)
) ENGINE=InnoDB;

-- TABLE 4: invoices
CREATE TABLE invoices (
    invoice_id INT AUTO_INCREMENT,
    entry_id INT NOT NULL,
    invoice_number VARCHAR(50) NOT NULL,
    invoice_date DATE NOT NULL,
    total_amount DECIMAL(12, 2) NOT NULL,
    CONSTRAINT pk_invoices PRIMARY KEY (invoice_id),
    CONSTRAINT uq_invoices_entry UNIQUE (entry_id),
    CONSTRAINT uq_invoices_number UNIQUE (invoice_number),
    CONSTRAINT fk_invoices_entry FOREIGN KEY (entry_id)
        REFERENCES transport_entries(entry_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_invoices_total CHECK (total_amount >= 0)
) ENGINE=InnoDB;

-- ============================================================================
-- 9. INSERT SAMPLE RECORDS
-- ============================================================================

-- At least 5 parties (6 inserted)
INSERT INTO parties (party_name, address, gstin) VALUES
('Apex Steel & Alloys Pvt. Ltd.', 'Plot 45, MIDC Industrial Area, Pune, Maharashtra', '27AABCA1234F1Z5'),
('Bharat Cement Distributors', '18 Ring Road, Transport Nagar, Nagpur, Maharashtra', '27AAACB5678G1Z2'),
('Shree Ganesh Agro Industries', 'Sector 12, GIDC Estate, Surat, Gujarat', '24AAACS9012H1Z8'),
('Mahalaxmi Construction Co.', '204 Builders Plaza, Thane West, Maharashtra', '27AABCM3456J1Z1'),
('Deccan Infra Projects Ltd.', '78 Jubilee Hills Road, Hyderabad, Telangana', '36AAACD7890K1Z4'),
('Kaveri Packaging Solutions', '91 Peenya Industrial Area, Bengaluru, Karnataka', '29AAACK2345L1Z9');

-- At least 5 vehicles (6 inserted)
INSERT INTO vehicles (vehicle_number, vehicle_type) VALUES
('MH-12-TR-4521', '12-Wheeler Truck'),
('MH-14-HG-8890', 'Trailer 40ft'),
('GJ-05-BX-3312', '10-Wheeler Tipper'),
('MH-04-DK-7745', 'Container 32ft'),
('TS-09-UC-1198', '6-Wheeler Lorry'),
('KA-01-MN-6630', 'Flatbed Trailer');

-- At least 15 transportation entries (16 inserted across multiple months)
INSERT INTO transport_entries (party_id, vehicle_id, transport_date, dc_number, loading, unloading, quantity, rate) VALUES
(1, 1, '2026-01-05', 'DC-2026-001', 'Pune MIDC', 'Mumbai Port', 18.50, 1200.00),
(2, 2, '2026-01-12', 'DC-2026-002', 'Nagpur Plant', 'Pune Warehouse', 25.00, 950.00),
(3, 3, '2026-01-19', 'DC-2026-003', 'Surat GIDC', 'Vapi Depot', 14.00, 800.00),
(1, 4, '2026-01-26', 'DC-2026-004', 'Pune MIDC', 'Nashik Hub', 12.00, 1100.00),
(4, 1, '2026-02-03', 'DC-2026-005', 'Thane Yard', 'Navi Mumbai Site', 20.00, 750.00),
(5, 5, '2026-02-10', 'DC-2026-006', 'Hyderabad Depot', 'Solapur Site', 16.50, 1300.00),
(2, 2, '2026-02-15', 'DC-2026-007', 'Nagpur Plant', 'Aurangabad Yard', 22.00, 1050.00),
(6, 6, '2026-02-22', 'DC-2026-008', 'Bengaluru Peenya', 'Hosur Industrial Park', 10.00, 900.00),
(1, 1, '2026-03-04', 'DC-2026-009', 'Pune MIDC', 'Chakan Plant', 15.00, 650.00),
(3, 4, '2026-03-11', 'DC-2026-010', 'Surat GIDC', 'Ahmedabad Hub', 19.00, 1150.00),
(4, 3, '2026-03-18', 'DC-2026-011', 'Thane Yard', 'Pune Highway Site', 24.00, 850.00),
(5, 5, '2026-03-25', 'DC-2026-012', 'Hyderabad Depot', 'Vijayawada Yard', 17.50, 1250.00),
(2, 2, '2026-04-02', 'DC-2026-013', 'Nagpur Plant', 'Raipur Depot', 28.00, 1000.00),
(1, 4, '2026-04-09', 'DC-2026-014', 'Pune MIDC', 'Kolhapur Foundry', 13.50, 1180.00),
(6, 6, '2026-04-16', 'DC-2026-015', 'Bengaluru Peenya', 'Chennai Port', 21.00, 1400.00),
(3, 3, '2026-04-23', 'DC-2026-016', 'Surat GIDC', 'Vadodara Unit', 11.00, 780.00);

-- At least 5 invoices (6 inserted matching entries 1..6)
INSERT INTO invoices (entry_id, invoice_number, invoice_date, total_amount)
SELECT entry_id, CONCAT('INV-2026-', LPAD(entry_id, 4, '0')), DATE_ADD(transport_date, INTERVAL 1 DAY), amount
FROM transport_entries
WHERE entry_id <= 6;

-- ============================================================================
-- 10-21. MANDATORY SQL QUERIES & OPERATIONS
-- ============================================================================

-- 10. Basic SELECT queries
SELECT * FROM parties ORDER BY party_name ASC;
SELECT * FROM vehicles ORDER BY vehicle_number ASC;
SELECT entry_id, transport_date, dc_number, quantity, rate, amount FROM transport_entries;

-- 11. UPDATE query (example: update address for a specific party)
UPDATE parties
SET address = 'Plot 45-B, MIDC Industrial Area, Chinchwad, Pune, Maharashtra'
WHERE party_id = 1;

-- 12. DELETE query (safe delete on a temporary unreferenced record)
INSERT INTO vehicles (vehicle_number, vehicle_type) VALUES ('MH-99-TEMP-0001', 'Test Van');
DELETE FROM vehicles WHERE vehicle_number = 'MH-99-TEMP-0001';

-- 13. INNER JOIN: Party-wise transportation records
SELECT
    te.entry_id,
    te.transport_date,
    p.party_name,
    v.vehicle_number,
    te.dc_number,
    te.loading,
    te.unloading,
    te.quantity,
    te.rate,
    te.amount
FROM transport_entries te
INNER JOIN parties p ON te.party_id = p.party_id
INNER JOIN vehicles v ON te.vehicle_id = v.vehicle_id
WHERE p.party_id = 1
ORDER BY te.transport_date DESC;

-- 14. LEFT JOIN: Transportation entries with optional invoice status
SELECT
    te.entry_id,
    te.transport_date,
    p.party_name,
    te.dc_number,
    te.amount,
    i.invoice_number,
    i.invoice_date
FROM transport_entries te
INNER JOIN parties p ON te.party_id = p.party_id
LEFT JOIN invoices i ON te.entry_id = i.entry_id
ORDER BY te.entry_id ASC;

-- 15 & 16. WHERE + BETWEEN: Date-range / Month-wise transportation records
SELECT
    te.entry_id,
    te.transport_date,
    p.party_name,
    v.vehicle_number,
    te.loading,
    te.unloading,
    te.amount
FROM transport_entries te
INNER JOIN parties p ON te.party_id = p.party_id
INNER JOIN vehicles v ON te.vehicle_id = v.vehicle_id
WHERE te.transport_date BETWEEN '2026-02-01' AND '2026-02-28'
ORDER BY te.transport_date ASC;

-- Month-wise filtering using YEAR() and MONTH()
SELECT
    te.entry_id,
    te.transport_date,
    p.party_name,
    te.dc_number,
    te.amount
FROM transport_entries te
INNER JOIN parties p ON te.party_id = p.party_id
WHERE YEAR(te.transport_date) = 2026 AND MONTH(te.transport_date) = 3;

-- 17. LIKE: Search parties or locations
SELECT party_id, party_name, gstin
FROM parties
WHERE party_name LIKE '%Steel%' OR address LIKE '%Pune%';

-- 18, 19, 20, 21. GROUP BY, HAVING & Aggregate Functions (SUM, COUNT, AVG, MIN, MAX)

-- Party-wise total amount (with HAVING filter for parties above 30,000)
SELECT
    p.party_id,
    p.party_name,
    COUNT(te.entry_id) AS total_loads,
    SUM(te.quantity) AS total_quantity,
    SUM(te.amount) AS total_amount,
    AVG(te.amount) AS avg_load_amount
FROM parties p
LEFT JOIN transport_entries te ON p.party_id = te.party_id
GROUP BY p.party_id, p.party_name
HAVING SUM(te.amount) > 30000
ORDER BY total_amount DESC;

-- Monthly summary
SELECT
    DATE_FORMAT(transport_date, '%Y-%m') AS transport_month,
    COUNT(entry_id) AS total_loads,
    SUM(quantity) AS total_quantity,
    SUM(amount) AS total_amount
FROM transport_entries
GROUP BY DATE_FORMAT(transport_date, '%Y-%m')
ORDER BY transport_month ASC;

-- Vehicle-wise transportation
SELECT
    v.vehicle_id,
    v.vehicle_number,
    v.vehicle_type,
    COUNT(te.entry_id) AS trips_count,
    COALESCE(SUM(te.amount), 0) AS total_revenue
FROM vehicles v
LEFT JOIN transport_entries te ON v.vehicle_id = te.vehicle_id
GROUP BY v.vehicle_id, v.vehicle_number, v.vehicle_type
ORDER BY total_revenue DESC;

-- Invoice details combining all 4 tables
SELECT
    i.invoice_id,
    i.invoice_number,
    i.invoice_date,
    i.total_amount,
    p.party_name,
    p.address,
    p.gstin,
    v.vehicle_number,
    v.vehicle_type,
    te.transport_date,
    te.dc_number,
    te.loading,
    te.unloading,
    te.quantity,
    te.rate
FROM invoices i
INNER JOIN transport_entries te ON i.entry_id = te.entry_id
INNER JOIN parties p ON te.party_id = p.party_id
INNER JOIN vehicles v ON te.vehicle_id = v.vehicle_id
ORDER BY i.invoice_date DESC;

-- Highest transportation amount
SELECT
    te.entry_id,
    te.transport_date,
    p.party_name,
    te.loading,
    te.unloading,
    te.amount
FROM transport_entries te
INNER JOIN parties p ON te.party_id = p.party_id
ORDER BY te.amount DESC
LIMIT 1;

-- Total business amount & overall aggregates
SELECT
    COUNT(entry_id) AS total_loads,
    SUM(amount) AS total_business_amount,
    AVG(amount) AS average_load_amount,
    MIN(amount) AS minimum_load_amount,
    MAX(amount) AS maximum_load_amount
FROM transport_entries;

-- ============================================================================
-- 22. CREATE VIEWS
-- ============================================================================

CREATE VIEW vw_transport_summary AS
SELECT
    te.entry_id,
    te.transport_date,
    te.dc_number,
    p.party_id,
    p.party_name,
    v.vehicle_id,
    v.vehicle_number,
    v.vehicle_type,
    te.loading,
    te.unloading,
    te.quantity,
    te.rate,
    te.amount,
    i.invoice_id,
    i.invoice_number
FROM transport_entries te
INNER JOIN parties p ON te.party_id = p.party_id
INNER JOIN vehicles v ON te.vehicle_id = v.vehicle_id
LEFT JOIN invoices i ON te.entry_id = i.entry_id;

CREATE VIEW vw_party_billing_summary AS
SELECT
    p.party_id,
    p.party_name,
    p.gstin,
    COUNT(te.entry_id) AS total_loads,
    COALESCE(SUM(te.quantity), 0) AS total_quantity,
    COALESCE(SUM(te.amount), 0) AS total_amount
FROM parties p
LEFT JOIN transport_entries te ON p.party_id = te.party_id
GROUP BY p.party_id, p.party_name, p.gstin;

CREATE VIEW vw_invoice_details AS
SELECT
    i.invoice_id,
    i.invoice_number,
    i.invoice_date,
    i.total_amount,
    te.entry_id,
    te.transport_date,
    te.dc_number,
    te.loading,
    te.unloading,
    te.quantity,
    te.rate,
    p.party_id,
    p.party_name,
    p.address AS party_address,
    p.gstin AS party_gstin,
    v.vehicle_id,
    v.vehicle_number,
    v.vehicle_type
FROM invoices i
INNER JOIN transport_entries te ON i.entry_id = te.entry_id
INNER JOIN parties p ON te.party_id = p.party_id
INNER JOIN vehicles v ON te.vehicle_id = v.vehicle_id;

-- ============================================================================
-- 23. TRANSACTIONS (START TRANSACTION, COMMIT, ROLLBACK)
-- ============================================================================

-- Transaction 1: Generate an invoice atomically and COMMIT
START TRANSACTION;

INSERT INTO invoices (entry_id, invoice_number, invoice_date, total_amount)
SELECT entry_id, 'INV-2026-0007', '2026-02-16', amount
FROM transport_entries
WHERE entry_id = 7
  AND NOT EXISTS (SELECT 1 FROM invoices WHERE entry_id = 7);

COMMIT;

-- Transaction 2: Demonstrate ROLLBACK on invalid/cancelled entry
START TRANSACTION;

INSERT INTO parties (party_name, address, gstin)
VALUES ('Temporary Rollback Party', 'Test Address', '27TEMP0000A1Z0');

-- Undo the insert using ROLLBACK
ROLLBACK;
