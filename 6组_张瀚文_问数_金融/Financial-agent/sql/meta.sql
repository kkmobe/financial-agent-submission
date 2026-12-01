-- 建库脚本负责向这四张元数据表写入说明。
CREATE DATABASE IF NOT EXISTS financial_meta CHARACTER SET utf8mb4;
USE financial_meta;

CREATE TABLE IF NOT EXISTS table_info (
    id VARCHAR(64) PRIMARY KEY,
    name VARCHAR(128) NOT NULL,
    role VARCHAR(32) NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS column_info (
    id VARCHAR(64) PRIMARY KEY,
    name VARCHAR(128) NOT NULL,
    `type` VARCHAR(64) NOT NULL,
    role VARCHAR(32) NOT NULL,
    examples JSON NOT NULL,
    description TEXT NOT NULL,
    alias JSON NOT NULL,
    table_id VARCHAR(64) NOT NULL
);

CREATE TABLE IF NOT EXISTS metric_info (
    id VARCHAR(64) PRIMARY KEY,
    name VARCHAR(128) NOT NULL,
    description TEXT NOT NULL,
    relevant_columns JSON NOT NULL,
    alias JSON NOT NULL
);

CREATE TABLE IF NOT EXISTS column_metric (
    column_id VARCHAR(64) NOT NULL,
    metric_id VARCHAR(64) NOT NULL,
    PRIMARY KEY (column_id, metric_id)
);

