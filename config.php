<?php
session_start();

/* DATABASE CONNECTION */
$conn = new mysqli("localhost", "root", "", "clinic_db");

if ($conn->connect_error) {
    die("Connection failed: " . $conn->connect_error);
}

/* ---------------------------
   CREATE TABLES
----------------------------*/

/* Doctors Table */
$conn->query("CREATE TABLE IF NOT EXISTS doctors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) UNIQUE,
    password VARCHAR(255)
)");

/* Patients Table */
$conn->query("CREATE TABLE IF NOT EXISTS patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT NOT NULL,
    disease VARCHAR(200) NOT NULL
)");

/* Reports Table */
$conn->query("CREATE TABLE IF NOT EXISTS reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    report_file VARCHAR(255) NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE
)");

/* ---------------------------
   DEFAULT DOCTOR ACCOUNT
----------------------------*/

$check = $conn->query("SELECT * FROM doctors WHERE username='doctor'");

if($check->num_rows == 0){

    $hashed_password = password_hash("1234", PASSWORD_DEFAULT);

    $stmt = $conn->prepare("INSERT INTO doctors (username, password) VALUES (?, ?)");
    $username = "doctor";
    $stmt->bind_param("ss", $username, $hashed_password);
    $stmt->execute();
}
?>
