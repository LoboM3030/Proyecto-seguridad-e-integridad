import pytest
from flask import url_for
from app import app, conectar_db
from werkzeug.security import generate_password_hash


def test_login_exitoso(client):
    response = client.post('/login', data={'email': 'test@example.com', 'password': 'correct_password'}, follow_redirects=True)
    assert response.request.path == '/buscarContacto'  


def test_login_contraseña_incorrecta(client):
    response = client.post('/login', data={'email': 'test@example.com', 'password': 'wrong_password'}, follow_redirects=False)

    assert 'Credenciales incorrectas' in response.data.decode('utf-8')
    assert response.status_code == 200  


def test_login_email_no_registrado(client):
    response = client.post('/login', data={'email': 'no_existe@example.com', 'password': 'alguna_contraseña'}, follow_redirects=False)
    
    assert "Credenciales incorrectas" in response.data.decode('utf-8')
    assert response.status_code == 200  


def test_registro_email_duplicado(client):
    datos_registro_duplicado = {
        'email': 'admin@example.com',
        'password': 'contraseña_valida',
        'rol': 1
    }

    client.post('/registro', data=datos_registro_duplicado, follow_redirects=True)

    response = client.post('/registro', data=datos_registro_duplicado, follow_redirects=True)
    assert "Este email ya está registrado." in response.data.decode('utf-8')
    assert response.status_code == 200

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = %s", (datos_registro_duplicado['email'],))
    usuarios = cursor.fetchall()
    cursor.close()
    conn.close()

    assert len(usuarios) == 1


def test_registro_campos_vacios(client):
    datos_incompletos = {
        'email': '',
        'password': 'contraseña_valida',
        'rol': 1
    }

    response = client.post('/registro', data=datos_incompletos, follow_redirects=True)
    assert response.status_code == 200
    print(response.get_data(as_text=True))
    assert "Por favor, complete todos los campos." in response.get_data(as_text=True)


def test_buscar_contacto_exitoso(client, crear_contacto_prueba):
    client.post('/login', data={'email': 'test@example.com', 'password': 'correct_password'})

    response = client.get('buscarContacto', query_string={'nombre': 'Pablo'}, follow_redirects=True)
    assert response.status_code == 200
    assert 'Pablo' in response.get_data(as_text=True) 


def test_guardar_contacto_exitoso(client):
    client.post('/login', data={'email': 'test@example.com', 'password': 'correct_password'})
    datos_contacto = {
        'nombre': 'Juan',
        'apellido': 'Gonzalez',
        'email': 'juan.gonzalez@example.com',
        'telefono': '987654321',
        'fechaNacimiento': '1990-05-15',
        'ubicacion': 'Buenos Aires',
        'tags': 'amigo'
    }
    response = client.post('/guardar_contacto', data=datos_contacto, follow_redirects=True)
    
    assert response.status_code == 200
    assert 'Contacto guardado exitosamente.' in response.get_data(as_text=True)

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM contacts WHERE email = %s", (datos_contacto['email'],))
    contacto = cursor.fetchone()
    assert contacto is not None
    assert contacto[1] == 'Juan'
    cursor.fetchall()
    
    cursor.execute("DELETE FROM contacts WHERE email = %s", (datos_contacto['email'],))
    conn.commit()
    cursor.close()
    conn.close()


def test_login_input_largo(client):
    email_largo = 'a' * 300 + '@example.com'
    password_larga = 'a' * 300

    response = client.post('/login', data={'email': email_largo, 'password': password_larga}, follow_redirects=True)
    assert response.status_code == 200
    assert "Formato o longitud de email/contraseña incorrecto" in response.data.decode('utf-8')


def test_registro_email_invalido(client):
    email_invalido = 'email_incorrecto_sin_arroba_y_dominio'
    datos_registro = {
        'email': email_invalido,
        'password': 'valid_password',
        'rol': 1
    }

    response = client.post('/registro', data=datos_registro, follow_redirects=True)
    assert response.status_code == 200
    assert "Formato de email invalido" in response.data.decode('utf-8')


#def test_buscar_contacto_sin_acceso(client):
#    client.post('/login', data={'email': 'test@example.com', 'password': 'correct_password'})

#    response = client.get('/buscarContacto', follow_redirects=True)
#    assert response.status_code == 200
#    assert 'Login' in response.get_data(as_text=True)
#    assert 'No tienes acceso a esta página.' in response.get_data(as_text=True)

