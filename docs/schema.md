
# Database Schema

This document describes the database structure of the application.

## Entity Relationship Diagram

```mermaid
erDiagram
    users ||--o{ transactions : "owns"
    categories ||--o{ transactions : "classifies"

    users {
        integer id PK
        varchar email UK
        varchar password_hash
        timestamptz created_at
    }

    categories {
        integer id PK
        varchar name
        varchar type
    }

    transactions {
        uuid id PK
        integer user_id FK
        integer category_id FK
        varchar type FK
        numeric amount
        date date
        varchar note
        timestamptz created_at
        timestamptz updated_at
    }
```
