SELECT * FROM hospital_db.reports;
SELECT 
reports.id,
patients.name AS patient_name,
reports.report_title,
reports.diagnosis,
reports.symptoms,
reports.treatment
FROM reports
JOIN patients ON reports.patient_id = patients.id;
SELECT 
tasks.id,
patients.name AS patient_name,
tasks.task_description,
tasks.date,
tasks.status
FROM tasks
JOIN patients ON tasks.patient_id = patients.id;