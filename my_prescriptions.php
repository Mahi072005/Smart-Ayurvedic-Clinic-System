<?php
session_start();
include("../config.php");

if($_SESSION['role'] != 'patient'){
    header("Location: ../login1.php");
}

$patient_id = $_SESSION['user_id'];

$prescriptions = mysqli_query($conn,"SELECT * FROM prescriptions WHERE patient_id='$patient_id'");
?>

<!DOCTYPE html>
<html>
<head>
<title>My Prescriptions</title>
<link rel="stylesheet" href="../assets/style1.css">
</head>
<body>

<div class="dashboard">
<div class="sidebar">
    <a href="patient_dashboard.php">Back</a>
</div>

<div class="content">
<h2>My Prescriptions</h2>

<table border="1" width="100%">
<tr>
    <th>Doctor ID</th>
    <th>Diagnosis</th>
    <th>Medicine</th>
    <th>Date</th>
</tr>

<?php while($row = mysqli_fetch_assoc($prescriptions)){ ?>
<tr>
    <td><?php echo $row['doctor_id']; ?></td>
    <td><?php echo $row['diagnosis']; ?></td>
    <td><?php echo $row['medicines']; ?></td>
    <td><?php echo $row['created_at']; ?></td>
</tr>
<?php } ?>

</table>
</div>
</div>

</body>
</html>
