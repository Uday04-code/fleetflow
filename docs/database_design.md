# FleetFlow — Database Design Documentation

## 1. Overview
FleetFlow uses a normalized relational schema in **MySQL 8+** (`fleetflow` database, `InnoDB` engine, `utf8mb4_unicode_ci` collation) consisting of four core tables: `parties`, `vehicles`, `transport_entries`, and `invoices`.

## 2. Entity-Relationship (ER) Diagram

```mermaid
erDiagram
    PARTIES ||--o{ TRANSPORT_ENTRIES : "books"
    VEHICLES ||--o{ TRANSPORT_ENTRIES : "carries"
    TRANSPORT_ENTRIES ||--o| INVOICES : "generates"

    PARTIES {
        int party_id PK
        varchar party_name "NOT NULL"
        text address
        varchar gstin "UNIQUE"
    }

    VEHICLES {
        int vehicle_id PK
        varchar vehicle_number "NOT NULL, UNIQUE"
        varchar vehicle_type
    }

    TRANSPORT_ENTRIES {
        int entry_id PK
        int party_id FK
        int vehicle_id FK
        date transport_date "NOT NULL"
        varchar dc_number
        varchar loading "NOT NULL"
        varchar unloading "NOT NULL"
        decimal quantity "CHECK >= 0"
        decimal rate "CHECK >= 0"
        decimal amount "GENERATED (quantity * rate)"
    }

    INVOICES {
        int invoice_id PK
        int entry_id FK "UNIQUE"
        varchar invoice_number "NOT NULL, UNIQUE"
        date invoice_date "NOT NULL"
        decimal total_amount "CHECK >= 0"
    }
```

## 3. Table Structures & Constraints

| Table | Primary Key | Foreign Keys | Unique & Check Constraints |
|---|---|---|---|
| `parties` | `party_id` (AI) | — | `party_name NOT NULL`, `UNIQUE (gstin)` |
| `vehicles` | `vehicle_id` (AI) | — | `vehicle_number NOT NULL`, `UNIQUE (vehicle_number)` |
| `transport_entries` | `entry_id` (AI) | `party_id -> parties(party_id)`, `vehicle_id -> vehicles(vehicle_id)` (`ON DELETE RESTRICT ON UPDATE CASCADE`) | `CHECK (quantity >= 0)`, `CHECK (rate >= 0)`, `amount GENERATED ALWAYS AS (quantity * rate) STORED` |
| `invoices` | `invoice_id` (AI) | `entry_id -> transport_entries(entry_id)` (`ON DELETE RESTRICT ON UPDATE CASCADE`) | `UNIQUE (entry_id)`, `UNIQUE (invoice_number)`, `CHECK (total_amount >= 0)` |

## 4. Normalization Analysis

- **First Normal Form (1NF)**: All attributes are atomic (no repeating groups or comma-separated lists), and each row is uniquely identified by a primary key.
- **Second Normal Form (2NF)**: Every table has a single-column surrogate primary key, eliminating any possibility of partial functional dependency.
- **Third Normal Form (3NF)**: No transitive dependencies exist. Party details (`address`, `gstin`) depend solely on `party_id`, and vehicle details (`vehicle_type`) depend solely on `vehicle_id`. Separating master tables from `transport_entries` prevents data redundancy and update/delete anomalies.
