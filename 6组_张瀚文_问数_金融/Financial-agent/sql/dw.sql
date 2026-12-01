-- 本文件创建金融项目的独立业务库，数据均为虚构示例。
CREATE DATABASE IF NOT EXISTS financial_dw CHARACTER SET utf8mb4;
USE financial_dw;#项目账号 atguigu 还没有 financial_dw 的访问权限，还需要执行命令，老师的代码有GRANT ALL PRIVILEGES ON dw2.* TO 'atguigu'@'%';

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_id BIGINT NOT NULL PRIMARY KEY,
    segment VARCHAR(24) NOT NULL,
    opened_on DATE NOT NULL
);
INSERT IGNORE INTO dim_customer (customer_id, segment, opened_on) VALUES
    (1, '普通', '2026-01-05'),
    (2, '银卡', '2026-01-10');

CREATE TABLE IF NOT EXISTS dim_account (
    account_id BIGINT NOT NULL PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    account_type VARCHAR(24) NOT NULL,
    account_status VARCHAR(24) NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id)
);
INSERT IGNORE INTO dim_account (account_id, customer_id, account_type, account_status) VALUES
    (101, 1, '储蓄', '正常'),
    (102, 2, '结算', '正常');

CREATE TABLE IF NOT EXISTS fact_transaction (
    transaction_id BIGINT NOT NULL PRIMARY KEY,
    account_id BIGINT NOT NULL,
    transaction_on DATE NOT NULL,
    direction VARCHAR(16) NOT NULL,
    amount DECIMAL(18,2) NOT NULL,
    FOREIGN KEY (account_id) REFERENCES dim_account (account_id)
);
INSERT IGNORE INTO fact_transaction (transaction_id, account_id, transaction_on, direction, amount) VALUES
    (1001, 101, '2026-02-01', '入账', 1500.5),
    (1002, 101, '2026-02-03', '出账', 200),
    (1003, 102, '2026-02-03', '入账', 300);

CREATE TABLE IF NOT EXISTS fact_wealth_order (
    wealth_order_id BIGINT NOT NULL PRIMARY KEY,
    account_id BIGINT NOT NULL,
    order_on DATE NOT NULL,
    order_type VARCHAR(16) NOT NULL,
    amount DECIMAL(18,2) NOT NULL,
    FOREIGN KEY (account_id) REFERENCES dim_account (account_id)
);
INSERT IGNORE INTO fact_wealth_order (wealth_order_id, account_id, order_on, order_type, amount) VALUES
    (2001, 101, '2026-02-03', '申购', 1000),
    (2002, 101, '2026-02-10', '赎回', 200);

CREATE TABLE IF NOT EXISTS fact_loan (
    loan_id BIGINT NOT NULL PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    disbursed_on DATE NOT NULL,
    principal DECIMAL(18,2) NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id)
);
INSERT IGNORE INTO fact_loan (loan_id, customer_id, disbursed_on, principal) VALUES
    (3001, 1, '2026-01-15', 5000),
    (3002, 2, '2026-02-06', 8000);

CREATE TABLE IF NOT EXISTS fact_repayment (
    repayment_id BIGINT NOT NULL PRIMARY KEY,
    loan_id BIGINT NOT NULL,
    paid_on DATE NOT NULL,
    paid_amount DECIMAL(18,2) NOT NULL,
    FOREIGN KEY (loan_id) REFERENCES fact_loan (loan_id)
);
INSERT IGNORE INTO fact_repayment (repayment_id, loan_id, paid_on, paid_amount) VALUES
    (4001, 3001, '2026-02-15', 500);

CREATE TABLE IF NOT EXISTS fact_overdue (
    overdue_id BIGINT NOT NULL PRIMARY KEY,
    loan_id BIGINT NOT NULL,
    snapshot_on DATE NOT NULL,
    days_overdue INT NOT NULL,
    overdue_amount DECIMAL(18,2) NOT NULL,
    FOREIGN KEY (loan_id) REFERENCES fact_loan (loan_id),
    UNIQUE (loan_id, snapshot_on)
);
INSERT IGNORE INTO fact_overdue (overdue_id, loan_id, snapshot_on, days_overdue, overdue_amount) VALUES
    (5001, 3002, '2026-03-31', 8, 350);

CREATE TABLE IF NOT EXISTS fact_risk_event (
    risk_event_id BIGINT NOT NULL PRIMARY KEY,
    customer_id BIGINT NOT NULL,
    event_on DATE NOT NULL,
    risk_level VARCHAR(16) NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id)
);
INSERT IGNORE INTO fact_risk_event (risk_event_id, customer_id, event_on, risk_level) VALUES
    (6001, 2, '2026-03-10', '中');

CREATE TABLE IF NOT EXISTS fact_collection (
    collection_id BIGINT NOT NULL PRIMARY KEY,
    loan_id BIGINT NOT NULL,
    handled_on DATE NOT NULL,
    handling_status VARCHAR(24) NOT NULL,
    FOREIGN KEY (loan_id) REFERENCES fact_loan (loan_id)
);
INSERT IGNORE INTO fact_collection (collection_id, loan_id, handled_on, handling_status) VALUES
    (7001, 3002, '2026-03-25', '已联系');

