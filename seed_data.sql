-- Fictional demonstration data for the Hospital Management System.
-- Run this only after schema.sql has completed successfully.

USE hospital_management_system;

INSERT IGNORE INTO department (department_id, name, location) VALUES
  (1, 'General Medicine', 'Block A - Floor 1'),
  (2, 'Cardiology', 'Block B - Floor 2'),
  (3, 'Pediatrics', 'Block A - Floor 2');

INSERT IGNORE INTO doctor (doctor_id, name, specialization, phone, department_id) VALUES
  (1, 'Dr. Ananya Rao', 'General Physician', '9000000001', 1),
  (2, 'Dr. Vikram Shah', 'Cardiologist', '9000000002', 2),
  (3, 'Dr. Meera Nair', 'Pediatrician', '9000000003', 3);

INSERT IGNORE INTO patient (patient_id, name, date_of_birth, gender, phone, email, address) VALUES
  (1, 'Aarav Kumar', '1998-05-14', 'Male', '9100000001', 'aarav.demo@example.com', 'Madanapalle'),
  (2, 'Diya Reddy', '2001-09-22', 'Female', '9100000002', 'diya.demo@example.com', 'Tirupati'),
  (3, 'Rohan Patel', '2014-02-03', 'Male', '9100000003', 'rohan.demo@example.com', 'Chittoor');

INSERT IGNORE INTO appointment (appointment_id, patient_id, doctor_id, appointment_at, status, notes) VALUES
  (1, 1, 1, CONCAT(CURDATE(), ' 10:00:00'), 'Pending', 'General health consultation'),
  (2, 2, 2, CONCAT(CURDATE(), ' 11:30:00'), 'Scheduled', 'Routine cardiac review'),
  (3, 3, 3, DATE_SUB(CONCAT(CURDATE(), ' 09:15:00'), INTERVAL 1 DAY), 'Completed', 'Pediatric follow-up');

INSERT IGNORE INTO admission (admission_id, patient_id, doctor_id, ward, admitted_at, discharged_at, status) VALUES
  (1, 2, 2, 'Cardiac Ward 2', '2026-11-29 08:30:00', NULL, 'Admitted');

INSERT IGNORE INTO prescription (prescription_id, appointment_id, medicine, dosage, instructions) VALUES
  (1, 3, 'Paracetamol 250 mg', 'One tablet twice daily', 'Take after food for three days');

INSERT IGNORE INTO bill (bill_id, patient_id, admission_id, total_amount, status) VALUES
  (1, 2, 1, 2500.00, 'Paid');

INSERT IGNORE INTO payment (payment_id, bill_id, amount, payment_method, paid_at) VALUES
  (1, 1, 2500.00, 'UPI', '2026-11-29 13:15:00');

-- Verification queries for MySQL command line.
SELECT 'Patients' AS item, COUNT(*) AS total FROM patient
UNION ALL SELECT 'Doctors', COUNT(*) FROM doctor
UNION ALL SELECT 'Appointments', COUNT(*) FROM appointment
UNION ALL SELECT 'Admissions', COUNT(*) FROM admission;
