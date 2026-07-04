<?php
include "config.php";

if(isset($_POST['login'])){

    $username = trim($_POST['username']);
    $password = trim($_POST['password']);

    if(!empty($username) && !empty($password)){

        // Prepared statement to prevent SQL Injection
        $stmt = $conn->prepare("SELECT * FROM doctors WHERE username=?");
        $stmt->bind_param("s", $username);
        $stmt->execute();
        $result = $stmt->get_result();

        if($result->num_rows > 0){

            $row = $result->fetch_assoc();

            // Verify hashed password
            if(password_verify($password, $row['password'])){
                $_SESSION['doctor'] = $row['username'];
                header("Location: dashboard.php");
                exit();
            } else {
                $error = "Invalid Password!";
            }

        } else {
            $error = "User Not Found!";
        }

    } else {
        $error = "Please fill all fields!";
    }
}
?>

<!DOCTYPE html>
<html>
<head>
<title>Doctor Login</title>
<link rel="stylesheet" href="style1.css">
</head>
<body>

<div class="container">
<div class="card">

<h2>Doctor Login</h2>

<form method="POST">
    <input type="text" name="username" placeholder="Username" required>
    <input type="password" name="password" placeholder="Password" required>
    <button type="submit" name="login">Login</button>
</form>

<?php 
if(isset($error)){
    echo "<p style='color:red; font-weight:bold;'>$error</p>";
}
?>

<p><b>Default Login:</b> doctor / 1234</p>

</div>
</div>

</body>
</html>
