CREATE DATABASE IF NOT EXISTS hospital_management_system;
USE hospital_management_system;
CREATE TABLE department (
  department_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL UNIQUE, location VARCHAR(100)
);
CREATE TABLE doctor (
  doctor_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL, specialization VARCHAR(100) NOT NULL,
  phone VARCHAR(20), department_id INT NOT NULL,
  FOREIGN KEY (department_id) REFERENCES department(department_id)
);
CREATE TABLE patient (
  patient_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL, date_of_birth DATE,
  gender ENUM('Female','Male','Other'), phone VARCHAR(20) NOT NULL,
  email VARCHAR(120), address VARCHAR(255)
);
CREATE TABLE appointment (
  appointment_id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL, doctor_id INT NOT NULL,
  appointment_at DATETIME NOT NULL,
  status ENUM('Pending','Scheduled','Completed','Cancelled') NOT NULL DEFAULT 'Scheduled',
  notes VARCHAR(255),
  FOREIGN KEY (patient_id) REFERENCES patient(patient_id),
  FOREIGN KEY (doctor_id) REFERENCES doctor(doctor_id)
);
CREATE TABLE admission (
  admission_id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL, doctor_id INT NOT NULL, ward VARCHAR(50) NOT NULL,
  admitted_at DATETIME NOT NULL, discharged_at DATETIME NULL,
  status ENUM('Admitted','Discharged') NOT NULL DEFAULT 'Admitted',
  FOREIGN KEY (patient_id) REFERENCES patient(patient_id),
  FOREIGN KEY (doctor_id) REFERENCES doctor(doctor_id)
);
CREATE TABLE prescription (
  prescription_id INT AUTO_INCREMENT PRIMARY KEY,
  appointment_id INT NOT NULL, medicine VARCHAR(150) NOT NULL,
  dosage VARCHAR(100) NOT NULL, instructions VARCHAR(255),
  FOREIGN KEY (appointment_id) REFERENCES appointment(appointment_id)
);
CREATE TABLE bill (
  bill_id INT AUTO_INCREMENT PRIMARY KEY,
  patient_id INT NOT NULL, admission_id INT NULL,
  total_amount DECIMAL(10,2) NOT NULL,
  status ENUM('Unpaid','Partially Paid','Paid') NOT NULL DEFAULT 'Unpaid',
  FOREIGN KEY (patient_id) REFERENCES patient(patient_id),
  FOREIGN KEY (admission_id) REFERENCES admission(admission_id)
);
CREATE TABLE payment (
  payment_id INT AUTO_INCREMENT PRIMARY KEY,
  bill_id INT NOT NULL, amount DECIMAL(10,2) NOT NULL,
  payment_method VARCHAR(50) NOT NULL, paid_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (bill_id) REFERENCES bill(bill_id)
);
CREATE TABLE app_user (
  user_id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE, password_hash VARCHAR(255) NOT NULL,
  role ENUM('Administrator','Receptionist','Doctor') NOT NULL
);
