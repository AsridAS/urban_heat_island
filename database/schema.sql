CREATE DATABASE IF NOT EXISTS uhi_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE uhi_db;

CREATE TABLE cities (
  city_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  state VARCHAR(100),
  country VARCHAR(100) DEFAULT 'India',
  center_lat DECIMAL(9,6) NOT NULL,
  center_lon DECIMAL(9,6) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_city (name, state)
);

CREATE TABLE locations (
  location_id INT AUTO_INCREMENT PRIMARY KEY,
  city_id INT NOT NULL,
  name VARCHAR(150) NOT NULL,
  location_type ENUM('ward','point') NOT NULL DEFAULT 'point',
  ward_number VARCHAR(20),
  latitude DECIMAL(9,6) NOT NULL,
  longitude DECIMAL(9,6) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_location (city_id, name),
  FOREIGN KEY (city_id) REFERENCES cities(city_id) ON DELETE CASCADE
);

CREATE TABLE users (
  user_id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  username VARCHAR(60) NOT NULL UNIQUE,
  email VARCHAR(150) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('admin','municipality') NOT NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  last_login TIMESTAMP NULL
);

CREATE TABLE datasets (
  dataset_id INT AUTO_INCREMENT PRIMARY KEY,
  city_id INT NOT NULL,
  name VARCHAR(150) NOT NULL,
  original_filename VARCHAR(255) NOT NULL,
  stored_filename VARCHAR(255) NOT NULL,
  source_description VARCHAR(255),
  temperature_type ENUM('air','lst','unknown') NOT NULL DEFAULT 'unknown',
  is_synthetic TINYINT(1) NOT NULL DEFAULT 0,
  row_count INT NOT NULL DEFAULT 0,
  status ENUM('validated','active','rejected') NOT NULL DEFAULT 'validated',
  column_mapping JSON,
  validation_report JSON,
  uploaded_by INT NOT NULL,
  uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (city_id) REFERENCES cities(city_id),
  FOREIGN KEY (uploaded_by) REFERENCES users(user_id)
);

CREATE TABLE environmental_data (
  record_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  dataset_id INT NOT NULL,
  location_id INT NOT NULL,
  record_date DATE NOT NULL,
  temperature_c DECIMAL(5,2),
  humidity_pct DECIMAL(5,2),
  rainfall_mm DECIMAL(7,2),
  ndvi DECIMAL(5,3),
  built_up_pct DECIMAL(5,2),
  elevation_m DECIMAL(7,2),
  tree_cover_pct DECIMAL(5,2),
  land_cover VARCHAR(60),
  extra_features JSON,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_record (dataset_id, location_id, record_date),
  INDEX idx_date (record_date),
  FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id) ON DELETE CASCADE,
  FOREIGN KEY (location_id) REFERENCES locations(location_id)
);

CREATE TABLE processed_data (
  processed_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  dataset_id INT NOT NULL,
  location_id INT NOT NULL,
  record_date DATE NOT NULL,
  features JSON NOT NULL,
  target_temperature DECIMAL(5,2),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_processed (dataset_id, location_id, record_date),
  FOREIGN KEY (dataset_id) REFERENCES datasets(dataset_id) ON DELETE CASCADE,
  FOREIGN KEY (location_id) REFERENCES locations(location_id)
);

CREATE TABLE model_training_history (
  training_id INT AUTO_INCREMENT PRIMARY KEY,
  trained_by INT NOT NULL,
  algorithm VARCHAR(50) NOT NULL,
  feature_list JSON NOT NULL,
  dataset_ids JSON NOT NULL,
  split_method VARCHAR(50) NOT NULL,
  train_rows INT NOT NULL,
  test_rows INT NOT NULL,
  mae DOUBLE,
  mse DOUBLE,
  rmse DOUBLE,
  r2 DOUBLE,
  model_path VARCHAR(255) NOT NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 0,
  trained_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (trained_by) REFERENCES users(user_id)
);

CREATE TABLE predictions (
  prediction_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  training_id INT NOT NULL,
  location_id INT NOT NULL,
  prediction_date DATE NOT NULL,
  predicted_temp DECIMAL(5,2) NOT NULL,
  actual_temp DECIMAL(5,2) NULL,
  risk_level VARCHAR(20) NOT NULL,
  created_by INT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_prediction (training_id, location_id, prediction_date),
  FOREIGN KEY (training_id) REFERENCES model_training_history(training_id),
  FOREIGN KEY (location_id) REFERENCES locations(location_id),
  FOREIGN KEY (created_by) REFERENCES users(user_id)
);

CREATE TABLE risk_thresholds (
  threshold_id INT AUTO_INCREMENT PRIMARY KEY,
  risk_level VARCHAR(20) NOT NULL UNIQUE,
  min_temp DECIMAL(5,2) NULL,   -- inclusive; NULL = no lower limit
  max_temp DECIMAL(5,2) NULL,   -- exclusive; NULL = no upper limit
  colour VARCHAR(10) NOT NULL,
  sort_order INT NOT NULL,
  is_alert_level TINYINT(1) NOT NULL DEFAULT 0
);

CREATE TABLE recommendations (
  recommendation_id INT AUTO_INCREMENT PRIMARY KEY,
  risk_level VARCHAR(20) NOT NULL,
  title VARCHAR(150) NOT NULL,
  description TEXT NOT NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (risk_level) REFERENCES risk_thresholds(risk_level)
);

CREATE TABLE heat_alerts (
  alert_id BIGINT AUTO_INCREMENT PRIMARY KEY,
  prediction_id BIGINT NOT NULL UNIQUE,
  location_id INT NOT NULL,
  risk_level VARCHAR(20) NOT NULL,
  title VARCHAR(200) NOT NULL,
  message TEXT NOT NULL,
  recommended_action TEXT,
  status ENUM('active','resolved') NOT NULL DEFAULT 'active',
  alert_date DATE NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (prediction_id) REFERENCES predictions(prediction_id) ON DELETE CASCADE,
  FOREIGN KEY (location_id) REFERENCES locations(location_id)
);

CREATE TABLE reports (
  report_id INT AUTO_INCREMENT PRIMARY KEY,
  generated_by INT NOT NULL,
  city_id INT NOT NULL,
  report_type VARCHAR(50) NOT NULL,
  parameters JSON,
  file_path VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (generated_by) REFERENCES users(user_id),
  FOREIGN KEY (city_id) REFERENCES cities(city_id)
);

-- ---------- Seed data ----------
-- Demonstration thresholds only, NOT official medical/government standards.
INSERT INTO risk_thresholds (risk_level, min_temp, max_temp, colour, sort_order, is_alert_level) VALUES
 ('Low',       NULL, 30.00, '#2e7d32', 1, 0),
 ('Moderate',  30.00, 33.00, '#f9a825', 2, 0),
 ('High',      33.00, 36.00, '#ef6c00', 3, 1),
 ('Very High', 36.00, NULL,  '#c62828', 4, 1);

-- Approximate map centre for Thalassery (used only to centre the map).
INSERT INTO cities (name, state, center_lat, center_lon)
VALUES ('Thalassery', 'Kerala', 11.7491, 75.4889);

INSERT INTO recommendations (risk_level, title, description) VALUES
 ('Low', 'Maintain green spaces', 'Maintain existing green spaces and continue regular environmental monitoring.'),
 ('Moderate', 'Increase shade and vegetation', 'Encourage tree planting, increase shaded areas and protect existing vegetation.'),
 ('High', 'Add cooling measures', 'Consider additional green spaces, reflective roofing and shaded pedestrian areas. Share heat safety information.'),
 ('Very High', 'Priority area for attention', 'Treat as a priority area: recommend urgent attention from municipal authorities, additional tree cover and cooling spaces, and display public heat safety information.');