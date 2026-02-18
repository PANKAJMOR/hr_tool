-- Employee Nomination Management System - Database Schema

-- ============================================
-- 1. EMPLOYEE MASTER TABLE
-- ============================================
CREATE TABLE employees (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    employee_code VARCHAR(50),
    department VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_employee_email ON employees(email);

-- ============================================
-- 2. ADMIN TABLE
-- ============================================
CREATE TABLE admin (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- 3. HR USERS TABLE
-- ============================================
CREATE TABLE hr_users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_hr_username ON hr_users(username);

-- ============================================
-- 4. EMPLOYEE SUBMISSIONS TABLE
-- ============================================
CREATE TABLE employee_submissions (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER REFERENCES employees(id) ON DELETE CASCADE,
    is_submitted BOOLEAN DEFAULT FALSE,
    edit_allowed BOOLEAN DEFAULT FALSE,
    submitted_at TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(employee_id)
);

-- ============================================
-- 5. NOMINATIONS TABLE (All 4 sections)
-- ============================================
CREATE TABLE nominations (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER REFERENCES employees(id) ON DELETE CASCADE,
    section_type VARCHAR(50) NOT NULL,
    nominee_name VARCHAR(255) NOT NULL,
    relationship VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    percentage_share DECIMAL(5,2) NOT NULL,
    email VARCHAR(255) NOT NULL,
    contact_number VARCHAR(20) NOT NULL,
    
    -- Guardian details (if nominee age < 18)
    guardian_required BOOLEAN DEFAULT FALSE,
    guardian_name VARCHAR(255),
    guardian_relationship VARCHAR(100),
    guardian_phone VARCHAR(20),
    guardian_email VARCHAR(255),
    guardian_dob DATE,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT check_percentage CHECK (percentage_share > 0 AND percentage_share <= 100),
    CONSTRAINT check_section_type CHECK (section_type IN ('gratuity', 'pf', 'insurance', 'settlement'))
);

CREATE INDEX idx_nomination_employee_section ON nominations(employee_id, section_type);

-- ============================================
-- 6. OTP TABLE
-- ============================================
CREATE TABLE otp_verification (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    otp_code VARCHAR(6) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    is_used BOOLEAN DEFAULT FALSE
);

CREATE INDEX idx_otp_email ON otp_verification(email);

-- ============================================
-- 7. SYSTEM LOGS TABLE
-- ============================================
CREATE TABLE system_logs (
    id SERIAL PRIMARY KEY,
    user_type VARCHAR(50),
    user_id INTEGER,
    action VARCHAR(255) NOT NULL,
    details TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

