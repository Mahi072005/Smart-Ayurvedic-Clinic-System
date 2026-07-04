// Patient Login
function patientLogin() {
    let name = document.getElementById("patientName").value;

    if (name === "") {
        alert("Enter name");
        return;
    }

    let patientId = "AYU" + Math.floor(1000 + Math.random() * 9000);

    let patientData = {
        name: name,
        id: patientId
    };

    localStorage.setItem("currentPatient", JSON.stringify(patientData));

    let patients = JSON.parse(localStorage.getItem("patients")) || [];
    patients.push(patientData);
    localStorage.setItem("patients", JSON.stringify(patients));

    window.location.href = "patient-dashboard.html";
}

// Load Patient Dashboard
if (window.location.pathname.includes("patient-dashboard")) {
    let patient = JSON.parse(localStorage.getItem("currentPatient"));

    document.getElementById("pName").innerText = patient.name;
    document.getElementById("pId").innerText = patient.id;

    let reports = JSON.parse(localStorage.getItem("reports")) || [];
    let myReports = reports.filter(r => r.patientId === patient.id);

    let reportDiv = document.getElementById("reports");
    if (myReports.length === 0) {
        reportDiv.innerHTML = "No reports uploaded yet.";
    } else {
        myReports.forEach(r => {
            reportDiv.innerHTML += `<p>📝 ${r.text}</p>`;
        });
    }
}

// Doctor Upload Report
function uploadReport() {
    let pid = document.getElementById("docPatientId").value;
    let text = document.getElementById("reportText").value;

    if (pid === "" || text === "") {
        alert("Fill all fields");
        return;
    }

    let reports = JSON.parse(localStorage.getItem("reports")) || [];
    reports.push({
        patientId: pid,
        text: text
    });

    localStorage.setItem("reports", JSON.stringify(reports));
    alert("Report uploaded successfully");
}

// View report using Patient ID (Privacy page)
function viewMyReport() {
    let enteredId = document.getElementById("searchPatientId").value;
    let reportDiv = document.getElementById("reportResult");

    if (enteredId === "") {
        alert("Please enter Patient ID");
        return;
    }

    let reports = JSON.parse(localStorage.getItem("reports")) || [];
    let matchedReports = reports.filter(r => r.patientId === enteredId);

    if (matchedReports.length === 0) {
        reportDiv.innerHTML = "<p>No report found for this Patient ID.</p>";
        return;
    }

    reportDiv.innerHTML = "<h3>Your Reports</h3>";
    matchedReports.forEach((r, index) => {
        reportDiv.innerHTML += `
            <div class="report-card">
                <strong>Report ${index + 1}</strong>
                <p>${r.text}</p>
            </div>
        `;
    });
}

/***************************************
 * PATIENT LOGIN (ID remains constant)
 ***************************************/
function patientLogin() {
    let name = document.getElementById("patientName").value.trim();

    if (name === "") {
        alert("Please enter your name");
        return;
    }

    // Fetch stored patients
    let patients = JSON.parse(localStorage.getItem("patients")) || [];

    // Check if patient already exists (same name)
    let existingPatient = patients.find(
        p => p.name.toLowerCase() === name.toLowerCase()
    );

    let patientData;

    if (existingPatient) {
        // Existing patient → use same ID
        patientData = existingPatient;
    } else {
        // New patient → generate new unique ID
        patientData = {
            name: name,
            id: "AYU" + Date.now().toString().slice(-6)
        };
        patients.push(patientData);
        localStorage.setItem("patients", JSON.stringify(patients));
    }

    // Save current logged-in patient
    localStorage.setItem("currentPatient", JSON.stringify(patientData));

    // Redirect to dashboard
    window.location.href = "patient-dashboard.html";
}

/***************************************
 * VIEW REPORT PAGE (Patient enters ID)
 ***************************************/
function viewMyReport() {
    let enteredId = document.getElementById("searchPatientId").value.trim();
    let reportDiv = document.getElementById("reportResult");

    if (enteredId === "") {
        alert("Please enter Patient ID");
        return;
    }

    let reports = JSON.parse(localStorage.getItem("reports")) || [];

    // Filter reports by Patient ID
    let matchedReports = reports.filter(r => r.patientId === enteredId);

    if (matchedReports.length === 0) {
        reportDiv.innerHTML = "<p>No reports found for this Patient ID.</p>";
        return;
    }

    reportDiv.innerHTML = "<h3>Your Medical Reports</h3>";

    matchedReports.forEach((r, index) => {
        reportDiv.innerHTML += `
            <div class="report-card">
                <strong>Report ${index + 1}</strong>
                <p>${r.text}</p>
            </div>
        `;
    });
}

/***************************************
 * DOCTOR UPLOAD REPORT
 ***************************************/
function uploadReport() {
    let pid = document.getElementById("docPatientId").value.trim();
    let text = document.getElementById("reportText").value.trim();

    if (pid === "" || text === "") {
        alert("Please fill all fields");
        return;
    }

    let reports = JSON.parse(localStorage.getItem("reports")) || [];

    reports.push({
        patientId: pid,
        text: text,
        date: new Date().toLocaleDateString()
    });

    localStorage.setItem("reports", JSON.stringify(reports));

    alert("Report uploaded successfully");

    document.getElementById("docPatientId").value = "";
    document.getElementById("reportText").value = "";
}

/***************************************
 * OPTIONAL: SAFETY CHECK FOR DASHBOARD
 ***************************************/
function checkPatientSession() {
    let patient = JSON.parse(localStorage.getItem("currentPatient"));
    if (!patient) {
        alert("Session expired. Please login again.");
        window.location.href = "patient-login.html";
    }
}
