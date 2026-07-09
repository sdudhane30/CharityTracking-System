-- CharityChain Database Schema
-- Run: mysql -u root -p < schema.sql

CREATE DATABASE IF NOT EXISTS charitychain CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE charitychain;

-- ── Users ──────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(150) NOT NULL,
    username        VARCHAR(80)  NOT NULL UNIQUE,
    email           VARCHAR(200) NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    mobile          VARCHAR(20),
    gender          ENUM('Male','Female','Other') DEFAULT 'Other',
    wallet_address  VARCHAR(42),
    role            ENUM('user','ngo','admin') DEFAULT 'user',
    status          ENUM('active','suspended','pending') DEFAULT 'active',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_role (role),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── NGOs ────────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS ngos (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT NOT NULL,
    name            VARCHAR(200) NOT NULL,
    username        VARCHAR(80)  NOT NULL UNIQUE,
    reg_number      VARCHAR(100),
    category        VARCHAR(100),
    mission         TEXT,
    icon            VARCHAR(10)  DEFAULT '🏛',
    wallet_address  VARCHAR(42),
    contract_address VARCHAR(42),  -- on-chain NGO contract ref
    total_received  DECIMAL(18,2) DEFAULT 0,
    total_used      DECIMAL(18,2) DEFAULT 0,
    balance         DECIMAL(18,2) DEFAULT 0,
    donor_count     INT          DEFAULT 0,
    fraud_score     INT          DEFAULT 80,
    fraud_status    ENUM('pending','verified','warning','flagged') DEFAULT 'pending',
    status          ENUM('active','suspended','pending') DEFAULT 'active',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_username (username),
    INDEX idx_category (category),
    INDEX idx_fraud_status (fraud_status),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── Transactions ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS transactions (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    tx_ref          VARCHAR(100) UNIQUE,
    from_user       VARCHAR(200),
    to_ngo          VARCHAR(200),
    from_address    VARCHAR(42),
    to_address      VARCHAR(42),
    amount          DECIMAL(18,2),
    amount_eth      DECIMAL(18,8),
    details         TEXT,
    tx_hash         VARCHAR(100),
    block_number    INT,
    tx_type         ENUM('donation','allocation','refund') DEFAULT 'donation',
    status          ENUM('pending','confirmed','failed','refunded') DEFAULT 'confirmed',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_tx_hash (tx_hash),
    INDEX idx_from (from_user),
    INDEX idx_to (to_ngo),
    INDEX idx_type (tx_type),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── Impact Proofs ────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS impact_proofs (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    ngo_username    VARCHAR(80) NOT NULL,
    title           VARCHAR(300),
    description     TEXT,
    amount          DECIMAL(18,2),
    category        VARCHAR(100),
    emoji           VARCHAR(10) DEFAULT '📋',
    img_url         TEXT,
    ipfs_hash       VARCHAR(200),
    on_chain_id     INT,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_ngo (ngo_username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── Projects ─────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS projects (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    ngo_username    VARCHAR(80) NOT NULL,
    name            VARCHAR(300),
    description     TEXT,
    budget          DECIMAL(18,2),
    received        DECIMAL(18,2) DEFAULT 0,
    status          ENUM('active','completed','paused') DEFAULT 'active',
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_ngo (ngo_username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── Fraud Reports ────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS fraud_reports (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    reporter        VARCHAR(200),
    ngo_username    VARCHAR(80),
    reason          TEXT,
    resolved        BOOLEAN DEFAULT FALSE,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_ngo (ngo_username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── Chatbot Logs ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS chatbot_logs (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    session_id      VARCHAR(100),
    user_message    TEXT,
    bot_response    TEXT,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_session (session_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
