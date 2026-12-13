# FleetFlow Database Design & ER Diagram

## 1. Entity-Relationship (ER) Diagram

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

## 2. Entity & Relationship Descriptions

1. **PARTIES (`parties`)**: Stores client/company master data (`party_id` PK, `party_name`, `address`, `gstin` UNIQUE).
2. **VEHICLES (`vehicles`)**: Stores transport fleet master data (`vehicle_id` PK, `vehicle_number` UNIQUE, `vehicle_type`).
3. **TRANSPORT_ENTRIES (`transport_entries`)**: Stores individual load transactions (`entry_id` PK, `party_id` FK, `vehicle_id` FK, `transport_date`, `dc_number`, `loading`, `unloading`, `quantity`, `rate`, `amount` generated column).
4. **INVOICES (`invoices`)**: Stores one billing document per transportation load (`invoice_id` PK, `entry_id` UNIQUE FK, `invoice_number` UNIQUE, `invoice_date`, `total_amount`).

### Cardinality
- **One Party → Many Transportation Entries** (`1:N`)
- **One Vehicle → Many Transportation Entries** (`1:N`)
- **One Transportation Entry → One Invoice** (`1:1`, enforced via `UNIQUE` constraint on `invoices.entry_id`)

## 3. Normalization (1NF, 2NF, 3NF)

- **First Normal Form (1NF)**: Every column holds atomic values (no multi-valued attributes or repeating groups), and every table has a single-column Primary Key.
- **Second Normal Form (2NF)**: All four tables use single-column surrogate Primary Keys (`party_id`, `vehicle_id`, `entry_id`, `invoice_id`), so partial dependency on a composite key is impossible; every non-key attribute depends on the entire Primary Key.
- **Third Normal Form (3NF)**: There are no transitive dependencies. Party attributes (`address`, `gstin`) depend only on `party_id` (not repeated in `transport_entries`), and Vehicle attributes (`vehicle_type`) depend only on `vehicle_id`. Storing them in separate master tables eliminates update, insertion, and deletion anomalies.
