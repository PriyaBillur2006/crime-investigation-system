-- Crime Investigation System Database Schema

DROP DATABASE IF EXISTS crime_system;
CREATE DATABASE crime_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE crime_system;

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('admin', 'police', 'public', 'authority') NOT NULL,
    full_name VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20),
    location VARCHAR(100),
    lat DECIMAL(10, 8),
    lng DECIMAL(11, 8),
    profile_image VARCHAR(255) DEFAULT 'default_profile.png',
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Categories Table
CREATE TABLE IF NOT EXISTS categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Complaints Table
CREATE TABLE IF NOT EXISTS complaints (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    title VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    location VARCHAR(100),
    lat DECIMAL(10, 8),
    lng DECIMAL(11, 8),
    category_id INT,
    status ENUM('Pending', 'Investigating', 'Solved', 'Rejected') DEFAULT 'Pending',
    priority_level ENUM('Low', 'Medium', 'High') DEFAULT 'Low',
    incident_time VARCHAR(100),
    evidence_image VARCHAR(255) NULL,
    assigned_officer_id INT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL,
    FOREIGN KEY (assigned_officer_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- FIR Table
CREATE TABLE IF NOT EXISTS firs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    complaint_id INT,
    police_id INT,
    description TEXT,
    section_act VARCHAR(100),
    approved_by_authority INT NULL,
    filed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
    FOREIGN KEY (police_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (approved_by_authority) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- CSR Table
CREATE TABLE IF NOT EXISTS csrs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    complaint_id INT,
    police_id INT,
    description TEXT,
    filed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
    FOREIGN KEY (police_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Case Updates Table (Timeline)
CREATE TABLE IF NOT EXISTS case_updates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    complaint_id INT,
    update_text TEXT NOT NULL,
    updated_by INT,
    is_internal BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
    FOREIGN KEY (updated_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Evidence Table
CREATE TABLE IF NOT EXISTS evidence (
    id INT AUTO_INCREMENT PRIMARY KEY,
    complaint_id INT,
    file_path VARCHAR(255) NOT NULL,
    file_type VARCHAR(50),
    uploaded_by INT,
    status ENUM('Pending', 'Approved', 'Rejected') DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
    FOREIGN KEY (uploaded_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Activity Logs Table
CREATE TABLE IF NOT EXISTS activity_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    action VARCHAR(255) NOT NULL,
    ip_address VARCHAR(45),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Notifications Table
CREATE TABLE IF NOT EXISTS notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    message TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Suspects Table for Face Recognition
CREATE TABLE IF NOT EXISTS suspects (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    alias VARCHAR(50),
    crime_history TEXT,
    risk_level ENUM('Low', 'Medium', 'High', 'Critical') DEFAULT 'Low',
    last_seen VARCHAR(100),
    image_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Crime Records Table (Historical/Static records for analysis)
CREATE TABLE IF NOT EXISTS crime_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT,
    description TEXT,
    location VARCHAR(100),
    status ENUM('Pending', 'Investigating', 'Solved'),
    date_committed DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Sample Data
INSERT INTO categories (name) VALUES ('Theft'), ('Assault'), ('Cyber Crime'), ('Fraud'), ('Homicide');

-- Default Users
INSERT INTO users (username, password, role, full_name, email, is_verified) 
VALUES ('admin', 'admin123', 'admin', 'System Administrator', 'admin@cis.com', TRUE);

INSERT INTO users (username, password, role, full_name, email, location, is_verified) 
VALUES ('police_officer', 'police123', 'police', 'Officer John Doe', 'john@police.com', 'Downtown', TRUE);

INSERT INTO users (username, password, role, full_name, email, location, is_verified) 
VALUES ('authority_boss', 'boss123', 'authority', 'Chief Commander', 'chief@cis.com', 'HQ', TRUE);

INSERT INTO users (username, password, role, full_name, email, location, is_verified) 
VALUES ('citizen_jane', 'user123', 'public', 'Jane Smith', 'jane@mail.com', 'North Side', TRUE);

INSERT INTO suspects (name, alias, crime_history, risk_level, last_seen) VALUES 
('Victor "Ghost" Vance', 'The Specter', 'Multiple counts of cyber espionage and data theft.', 'Critical', 'Sector 4 Metro'),
('Marcus Thorne', 'The Hammer', 'Extortion and organized racketeering.', 'High', 'Downtown Industrial'),
('Elena Rossi', 'Viper', 'Grand larceny and high-stakes fraud.', 'Medium', 'North Side Docks');
