import mysql.connector
import os

db_config = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', 'my-secret-pw'),
    'database': os.getenv('MYSQL_DB', 'mydatabase'),
}

try:
   
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    print("Conexión establecida con la base de datos.")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS contacts (
        id INT AUTO_INCREMENT PRIMARY KEY,
        nombre VARCHAR(50),
        apellido VARCHAR(50),
        email VARCHAR(100),
        telefono VARCHAR(20),
        fechaNacimiento DATE,
        ubicacion VARCHAR(100),
        tags VARCHAR(100)
    )
    """)
    print("Tabla 'contacts' creada o ya existe.")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS roles (
        id INT AUTO_INCREMENT PRIMARY KEY,
        role_name VARCHAR(50),
        permissions VARCHAR(100)
    )
    """)
    print("Tabla 'roles' creada o ya existe.")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        email VARCHAR(100) UNIQUE,
        password VARCHAR(255),
        role_id INT,
        FOREIGN KEY (role_id) REFERENCES roles(id)
    )
    """)
    print("Tabla 'users' creada o ya existe.")

    # Insertar datos
    #cursor.execute("INSERT INTO contacts (nombre, apellido, email, telefono) VALUES ('Juan', 'Pérez', 'juan@example.com', '123456789')")
    #cursor.execute("INSERT INTO roles (role_name, permissions) VALUES ('Admin', 'consultar, agregar, eliminar')")
    #cursor.execute("INSERT INTO roles (role_name, permissions) VALUES ('empleado', 'consultar')")
    #cursor.execute("INSERT INTO roles (role_name) VALUES ('invitado')")
    #cursor.execute("INSERT INTO roles (role_name, permissions) VALUES ('visitante', 'consultar')")

    #cursor.execute("""
    #UPDATE roles 
    #SET permissions = 
    #    CASE 
    #        WHEN FIND_IN_SET('modificar', permissions) = 0 
    #        THEN CONCAT(permissions, ', modificar') 
    #        ELSE permissions 
    #    END
    #WHERE role_name = 'Admin'
    #""")

    #cursor.execute("INSERT INTO users (email, password, role_id) VALUES ('juan@example.com', 'password123', 1)")
    
    conn.commit()
    print("Datos insertados en las tablas.")

except mysql.connector.Error as err:
    print(f"Error: {err}")
except Exception as e:
    print(f"Otro error: {e}")
finally:
    cursor.close()
    conn.close()
    print("Conexión cerrada.")
