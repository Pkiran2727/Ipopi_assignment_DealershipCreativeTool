-- Admin Users Table
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
);

-- Accounts / Brands Table
CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    brand_name TEXT UNIQUE NOT NULL
);

-- Dealerships Table
CREATE TABLE IF NOT EXISTS dealerships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL,
    dealership_name TEXT NOT NULL,
    assets_folder TEXT NOT NULL,
    FOREIGN KEY(account_id) REFERENCES accounts(id)
);

-- Insert Default Admin User (Password is 'admin123')
INSERT OR IGNORE INTO users (username, password_hash) VALUES ('admin', 'admin123');

-- Insert Initial Accounts
INSERT OR IGNORE INTO accounts (id, brand_name) VALUES (1, 'Tata');
INSERT OR IGNORE INTO accounts (id, brand_name) VALUES (2, 'Volkswagen');

-- Insert Initial Dealerships
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (1, 'Bellad Tata', 'Bellad-tata');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (1, 'Jasper Tata Delhi', 'Jasper-tata-delhi');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (1, 'Jasper Tata Guntur', 'Jasper-tata-guntur');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (1, 'Jasper Tata Hyderabad', 'Jasper-tata-hyderabad');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (1, 'Jasper Tata Vijayawada', 'Jasper-tata-vijayawada');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (1, 'Jasper Tata Vizag', 'Jasper-tata-vizag');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (1, 'Jayaraj Tata', 'Jayaraj-tata');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (1, 'Kaveri Tata', 'Kaveri-tata');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (1, 'Lakshmi Tata', 'Lakshmi-tata');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (1, 'Shiva Tata', 'Shiva-tata');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (1, 'True Sai', 'true-sai');

INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (2, 'VW Apple', 'VW-Apple');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (2, 'VW Autobhan', 'VW-Autobhan');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (2, 'VW Bangalore', 'VW-Bangalore');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (2, 'VW Dehradyun', 'VW-Dehradyun');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (2, 'VW Frontier', 'VW-Frontier');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (2, 'VW Gorakpur', 'VW-Gorakpur');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (2, 'VW Haldawani', 'VW-Haldawani');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (2, 'VW Hubli', 'VW-Hubli');
INSERT OR IGNORE INTO dealerships (account_id, dealership_name, assets_folder) VALUES (2, 'VW Jodhpur', 'VW-Jodhpur');
