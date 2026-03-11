-- ── Drop old table if exists (from old message app) ──
DROP TABLE IF EXISTS messages;

-- ── Grocery App Tables ────────────────────────────────

CREATE DATABASE IF NOT EXISTS grocery_db;
USE grocery_db;

CREATE TABLE IF NOT EXISTS products (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(200)   NOT NULL,
    category    VARCHAR(100),
    price       DECIMAL(10,2)  NOT NULL DEFAULT 0.00,
    stock       INT            DEFAULT 0,
    unit        VARCHAR(50)    DEFAULT 'piece',
    description TEXT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    customer    VARCHAR(200)   NOT NULL,
    phone       VARCHAR(20),
    items       TEXT,
    total       DECIMAL(10,2)  DEFAULT 0.00,
    order_time  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status      VARCHAR(50)    DEFAULT 'Confirmed'
);
