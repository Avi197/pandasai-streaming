-- init.sql

-- 1) Ensure application schema exists
CREATE SCHEMA IF NOT EXISTS public;

-- 2) Drop existing tables to allow redefinition (for fresh initialization)
DROP TABLE IF EXISTS public.user_login_tracker;
DROP TABLE IF EXISTS public.stock_data;
DROP TABLE IF EXISTS public.sale_cust_info;

-- 3) Create table to track daily login by user role
CREATE TABLE public.user_login_tracker (
    sale_id       TEXT      NOT NULL,     -- Identifier for the sale/account
    relation_code TEXT      NOT NULL,     -- Role code under the same sale
    login_date    DATE      NOT NULL,     -- Date of login (no time component)
    PRIMARY KEY (sale_id, relation_code)  -- Prevents duplicate entries per day-role
);

-- 4) Create customer info table with profile and financial metrics
CREATE TABLE public.sale_cust_info (
    data_hash              CHAR(32)     NOT NULL,
    sale_id                TEXT         NOT NULL,
    custid                 TEXT         NOT NULL,                           -- External customer ID
    user_id                TEXT         NOT NULL,                           -- Internal user identifier
    username               TEXT         NOT NULL,                           -- Login username
    fullname               TEXT         NOT NULL,                           -- Customer's full name
    date_of_birth          DATE,                                           -- Date of birth
    province_name          TEXT,                                           -- Province or city
    district_name          TEXT,                                           -- District or huyện
    sex                    TEXT         CHECK (sex IN ('M', 'F')),          -- Gender constraint

    -- Account and document status fields
    acctno                 TEXT,                                           -- Account number
    type                   TEXT,                                           -- Account type
    acctno_type            TEXT,                                           -- Combined account identifier
    contract_status        TEXT,                                           -- Contract completion status
    open_date_custid       DATE,                                           -- Account opening date
    signature_status       TEXT,                                           -- Signature auth status
    order_status           TEXT,                                           -- Order placement status
    pro_investor_flag      TEXT,                                           -- Professional investor flag
    active_flag            TEXT,                                           -- Account active flag
    ihc_status             TEXT,                                           -- IHC completion status

    -- Fee and NAV metrics
    fee_rate               DECIMAL(20,2),                                 -- Base transaction fee rate
    fee_rate_fix           DECIMAL(20,2),                                 -- Tiered fee rate
    trading_fee            DECIMAL(20,2),                                 -- Trading fee amount
    nav                    DECIMAL(20,2),                                 -- Net Asset Value
    nav_dlife              DECIMAL(20,2),                                 -- Dlife segment NAV
    nav_dsip               DECIMAL(20,2),                                 -- Dsip segment NAV
    nav_dstock             DECIMAL(20,2),                                 -- Dstock segment NAV

    -- 90-day averages and performance metrics
    avg_90days_dstock      DECIMAL(20,2), -- 90-day avg NAV for Dstock
    avg_90days_nav         DECIMAL(20,2), -- 90-day avg overall NAV
    avg_90days_match_value DECIMAL(20,2), -- 90-day avg matched order value
    roi                    DECIMAL(20,2), -- Current Rate Of Interest
    avg_90days_roi         DECIMAL(20,2), -- 90-day ROI
    roi_ta_smart           DECIMAL(20,2), -- ROI for TA Smart

    -- Debt and margin metrics
    debt_margin            DECIMAL(20,2), -- Average debt margin
    avg_90days_debt_amt    DECIMAL(20,2), -- 90-day avg debt amount
    debt_rate              DECIMAL(20,2), -- Debt interest rate
    rtt                    DECIMAL(20,2), -- RTT value
    pct_nav_change         DECIMAL(20,2), -- Percentage NAV change vs prior

    -- Transaction flows
    in_amt                 DECIMAL(20,2), -- Total inflows today
    out_amt                DECIMAL(20,2), -- Total outflows today
    net_amt                DECIMAL(20,2), -- Net flow (in_amt - out_amt)
    total_cash_amt         DECIMAL(20,2), -- Cash balance

    -- Security and bond holdings lists
--     symbol_stock_etf_cw    TEXT,           -- CSV: stocks/ETFs/CWs
--     symbol_derivative      TEXT,           -- CSV: derivatives
--     symbol_oef             TEXT,           -- CSV: open-end funds
--     symbol_vbond           TEXT,           -- CSV: V-Bonds
--     symbol_dbond           TEXT,           -- CSV: D-Bonds
--     symbol_other_bond      TEXT,           -- CSV: other bonds

    -- Loan and credit data
    total_dmoney_amt       DECIMAL(20,2),  -- Total term loan amount
    total_dcash_amt        DECIMAL(20,2),  -- Total overnight loan amount

    -- Product usage flags
--     active_last_day_product   TEXT,         -- Products active end of previous day
--     active_90_days_product    TEXT,         -- Products used in last 90 days
--     not_active_product        TEXT,         -- Products never used
--     registered_product        TEXT,         -- Products registered by user
--     not_registered_product    TEXT,         -- Products not registered
--     product_policy_list       TEXT,         -- Applicable product policies

    PRIMARY KEY (sale_id, user_id, acctno, custid, acctno_type)
);

-- 5) Indexes for sale_cust_info
CREATE INDEX IF NOT EXISTS idx_sale_cust_info_username
    ON public.sale_cust_info(username);

-- init_stock_data.sql

-- 6) Create table to track stock holdings per account (in same schema)
CREATE TABLE public.stock_data (
    data_hash              CHAR(32)     NOT NULL,
    acctno               TEXT             NOT NULL,                        -- Account number
    type                 TEXT,                                            -- Account type
    custid               TEXT             NOT NULL,                        -- Customer ID
    user_id               TEXT,                                            -- Internal user identifier
    fullname             TEXT,                                            -- Customer full name
    symbol               TEXT,                                            -- Security ticker
    security_type         TEXT,                                            -- Security type
    sector               TEXT,                                            -- Industry sector

    -- All formerly-integer metrics are now DECIMAL(20,2) for fixed precision
    total_quantity         DECIMAL(20,2),            -- Total quantity held
    trade_quantity         DECIMAL(20,2),            -- Quantity available for trade
    cost_price             DECIMAL(20,2),            -- Acquisition cost per unit
    market_price           DECIMAL(20,2),            -- Latest market price
    cost_value             DECIMAL(20,2),            -- Total cost value (cost_price * total_quantity)
    market_value           DECIMAL(20,2),            -- Total market value (market_price * total_quantity)
    pnl                    DECIMAL(20,2),            -- Profit/Loss
    pnl_ratio              DECIMAL(20,2),            -- P/L ratio
    deposit_quantity       DECIMAL(20,2),            -- Pending deposit quantity
    pending_quantity       DECIMAL(20,2),            -- Pending trade quantity
    t1                     DECIMAL(20,2),            -- T+1 settlement pending
    t2                     DECIMAL(20,2),            -- T+2 settlement pending
    ca_receiving           DECIMAL(20,2),            -- Pending corporate actions
    mortage_quantity       DECIMAL(20,2),            -- Quantity mortgaged
    transfer_quantity      DECIMAL(20,2),            -- Pending transfer quantity
    withdraw_quantity      DECIMAL(20,2),            -- Pending withdrawal quantity
    total_blocked_quantity DECIMAL(20,2),            -- Total blocked quantity

    PRIMARY KEY (user_id, acctno, custid, symbol)
);

-- 7) Index to accelerate queries by security symbol
CREATE INDEX IF NOT EXISTS idx_stock_data_symbol
    ON public.stock_data(symbol);
