import mysql.connector

def analyze_database():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="hospital_db"
        )
        cursor = conn.cursor(dictionary=True)

        # Get all tables
        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()
        print("Tables in hospital_db:")
        for table in tables:
            table_name = list(table.values())[0]
            print(f"- {table_name}")

            # Describe each table
            cursor.execute(f"DESCRIBE {table_name};")
            columns = cursor.fetchall()
            print(f"  Columns for {table_name}:")
            for col in columns:
                print(f"    - {col['Field']}: {col['Type']} {'NULL' if col['Null'] == 'YES' else 'NOT NULL'} {'AUTO_INCREMENT' if col['Extra'] == 'auto_increment' else ''}")
            print()

            # Sample data (first 5 rows)
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 5;")
            rows = cursor.fetchall()
            print(f"  Sample data for {table_name} (first 5 rows):")
            if rows:
                for row in rows:
                    print(f"    {row}")
            else:
                print("    No data")
            print()

        cursor.close()
        conn.close()
    except mysql.connector.Error as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    analyze_database()