import pytest
from flask import url_for
from app import app, conectar_db
from werkzeug.security import generate_password_hash
import re

@pytest.fixture
def limpiar_usuarios():
    yield  
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE email = %s", ('nuevo.usuario@example.com',))
    conn.commit()
    cursor.close()
    conn.close()

def test_registro_usuario_exitoso(client, limpiar_usuarios):
    datos_registro = {
        'email': 'nuevo.usuario@example.com',
        'password': 'contraseña_valida',
        'rol': 1  
    }

    response = client.post('/registro', data=datos_registro, follow_redirects=True)
    
    assert response.status_code == 200
    assert "Registro exitoso. Por favor, inicia sesión" in response.data.decode('utf-8')

    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = %s", (datos_registro['email'],))
    usuario = cursor.fetchone()
    cursor.close()
    conn.close()
    
    assert usuario is not None
    assert usuario[1] == datos_registro['email'] 

def test_registro_usuario_datos_invalidos(client):
    datos_invalidos = {
        'email': '',
        'password': 'contraseña_valida',
        'rol': 1
    }

    response = client.post('/registro', data=datos_invalidos, follow_redirects=True)
    
    assert response.status_code == 200
    assert "Por favor, complete todos los campos." in response.get_data(as_text=True)

def test_consultar_usuario(client, limpiar_usuarios):
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = %s", ('test@example.com',))
    usuario = cursor.fetchone()
    cursor.close()
    conn.close()

    assert usuario is not None  

    response = client.post('/login', data={'email': 'test@example.com', 'password': 'correct_password'}, follow_redirects=True)

    assert response.status_code == 200
    assert "buscar" in response.get_data(as_text=True) 


def test_registro_usuario_email_ya_existente(client, limpiar_usuarios):
    datos_registro = {
        'email': 'simpson@example.com',
        'password': 'contraseña_valida',
        'rol': 1
    }
    client.post('/registro', data=datos_registro, follow_redirects=True)

    datos_registro_duplicado = {
        'email': 'simpson@example.com',
        'password': 'contraseña_diferente',
        'rol': 2
    }

    response = client.post('/registro', data=datos_registro_duplicado, follow_redirects=True)

    assert response.status_code == 200
    print(response.get_data(as_text=True))
    assert re.search("Este email ya está registrado", response.get_data(as_text=True))


def test_consulta_usuario_no_autenticado(client):
    response = client.get('/user/3', follow_redirects=True)
    assert response.status_code == 401  
    assert "Debe iniciar sesión para acceder a esta página" in response.get_data(as_text=True)


def test_consulta_usuario_id_valido(client, limpiar_usuarios):
    datos_registro = {
        'email': 'usuario.consulta@example.com',
        'password': 'contraseña_valida',
        'rol': 1
    }
    client.post('/registro', data=datos_registro, follow_redirects=True)
    client.post('/login', data={'email': 'usuario.consulta@example.com', 'password': 'contraseña_valida'}, follow_redirects=True)
    response = client.get('/', follow_redirects=True)
    assert response.status_code == 200
    assert response.request.path == '/'  





