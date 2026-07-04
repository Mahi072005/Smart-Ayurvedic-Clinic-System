<?php
require 'vendor/autoload.php';

use Twilio\Rest\Client;

$sid    = "YOUR_TWILIO_SID";
$token  = "YOUR_TWILIO_TOKEN";
$twilio = new Client($sid, $token);

$orderID = $_POST['orderID'];
$phone   = $_POST['phone'];
$amount  = $_POST['amount'];

$message = "🎉 Payment Successful!\nOrder ID: $orderID\nAmount: ₹$amount\nThank you for shopping with Ayurveda Store.";
$twilio_sandbox_number = "whatsapp:+14155238886"; // Use the Twilio Sandbox number
$twilio->messages->create(
    "whatsapp:+91$phone",
    [
        "from" => $twilio_sandbox_number, 
        "body" => $message
    ]
);
echo "Message Sent";
?>
