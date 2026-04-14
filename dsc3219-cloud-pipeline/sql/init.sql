CREATE SCHEMA IF NOT EXISTS pipeline;

CREATE TABLE IF NOT EXISTS pipeline.raw_sales (
    order_id BIGINT,
    region TEXT,
    product TEXT,
    quantity INTEGER,
    unit_price NUMERIC(12, 2)
);
