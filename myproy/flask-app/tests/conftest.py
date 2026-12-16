import pytest
from werkzeug.security import generate_password_hash
from app import conectar_db, app

@pytest.fixture  
def client():
    app.config['TESTING'] = True
    client = app.test_client()

    conn = conectar_db() 
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (email, password, role_id) VALUES (%s, %s, %s)", 
                   ("test@example.com", generate_password_hash("correct_password"), 1))
    conn.commit()
    cursor.close()
    conn.close()

    yield client  

    conn = conectar_db()  
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE email = %s", ("test@example.com",))
    conn.commit()
    cursor.close()
    conn.close()


@pytest.fixture
def crear_contacto_prueba():
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO contacts (nombre, apellido, email, telefono) VALUES (%s, %s, %s, %s)", 
                   ("Pablo", "Alboran", "pablo.alboran@example.com", "123456789"))
    conn.commit()
    cursor.close()
    conn.close()
    yield

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM contacts WHERE nombre = %s", ("Pablo",))
    result = cursor.fetchall()
    print(f"Contactos con nombre Pablo: {result}") 
    cursor.execute("DELETE FROM contacts WHERE email = %s", ("pablo.alboran@example.com",))
    conn.commit()
    cursor.close()
    conn.close()



@pytest.fixture
def crear_usuario_admin():
    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM users WHERE email = %s", ("admin@example.com",))

    cursor.execute("INSERT INTO users (email, password, role_id) VALUES (%s, %s, %s)", 
                   ("admin@example.com", generate_password_hash("correct_password"), 1))
    conn.commit()
    cursor.close()
    conn.close()
    yield  

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE email = %s", ("admin@example.com",))
    conn.commit()
    cursor.close()
    conn.close()



@pytest.fixture
def crear_contacto_incorrecto():
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO contacts (nombre, apellido, email, telefono) VALUES (%s, %s, %s, %s)", 
                   ("Tian", "Perez", "tian.perez@example.com", "abc123"))  
    conn.commit()
    cursor.close()
    conn.close()
    yield

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM contacts WHERE email = %s", ("tian.perez@example.com",))
    conn.commit()
    cursor.close()
    conn.close()

@pytest.fixture
def crear_usuario_incorrecto():
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (email, password, role_id) VALUES (%s, %s, %s)", 
                   ("incorrect@example.com", generate_password_hash("wrong_password"), 1))
    conn.commit()
    cursor.close()
    conn.close()
    yield

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE email = %s", ("incorrect@example.com",))
    conn.commit()
    cursor.close()
    conn.close()

@pytest.fixture
def crear_rol_usuario():
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO roles (nombre) VALUES (%s)", ("Usuario",))  
    conn.commit()
    cursor.close()
    conn.close()
    yield

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM roles WHERE nombre = %s", ("Usuario",))
    conn.commit()
    cursor.close()
    conn.close()

