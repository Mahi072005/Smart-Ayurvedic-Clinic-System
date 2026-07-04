<?php
session_start();
include("../config.php");

if($_SESSION['role'] != 'patient'){
    header("Location: ../login1.php");
}

$patient_id = $_SESSION['user_id'];

$payments = mysqli_query($conn,"SELECT * FROM payments WHERE patient_id='$patient_id'");
?>

<!DOCTYPE html>
<html>
<head>
<title>Payment History</title>
<link rel="stylesheet" href="../assets/style.css">
</head>
<body>

<div class="dashboard">
<div class="sidebar">
    <a href="patient_dashboard.php">Back</a>
</div>

<div class="content">
<h2>Payment History</h2>

<table border="1" width="100%">
<tr>
    <th>Amount</th>
    <th>Status</th>
    <th>Date</th>
</tr>

<?php while($row = mysqli_fetch_assoc($payments)){ ?>
<tr>
    <td><?php echo $row['amount']; ?></td>
    <td><?php echo $row['status']; ?></td>
    <td><?php echo $row['created_at']; ?></td>
</tr>
<?php } ?>

</table>
</div>
</div>

</body>
</html>
