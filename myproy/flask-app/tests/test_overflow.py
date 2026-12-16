import pytest
from flask import url_for
from app import app, conectar_db
from werkzeug.security import generate_password_hash

def test_guardar_contacto_cadena_larga(client):
    client.post('/login', data={'email': 'test@example.com', 'password': 'correct_password'}, follow_redirects=True)

    datos_contacto = {
        'nombre': 'a' * 10000,  
        'apellido': 'Apellido',
        'email': 'contacto.largo@example.com',
        'telefono': '123456789',
        'fechaNacimiento': '1990-01-01',
        'ubicacion': 'Lugar',
        'tags': 'amigo'
    }

    response = client.post('/guardar_contacto', data=datos_contacto, follow_redirects=True)
    assert response.status_code == 400
    respuesta_json = response.json
    assert respuesta_json['mensaje'] == 'El campo "nombre" excede la longitud máxima permitida.'


def test_login_email_overflow(client):
    email_largo = 'a' * 300 + '@example.com'  
    password_valida = 'correct_password'
    response = client.post('/login', data={'email': email_largo, 'password': password_valida}, follow_redirects=True)
    assert response.status_code == 200
    assert "Formato o longitud de email/contraseña incorrecto" in response.data.decode('utf-8')

def test_login_password_overflow(client):
    email_valido = 'test@example.com'
    password_larga = 'a' * 300  
    response = client.post('/login', data={'email': email_valido, 'password': password_larga}, follow_redirects=True)
    assert response.status_code == 200
    assert "Formato o longitud de email/contraseña incorrecto" in response.data.decode('utf-8')


def test_registro_email_overflow(client):
    email_largo = 'a' * 300 + '@example.com'  
    datos_registro = {'email': email_largo, 'password': 'contraseña_valida', 'rol': 1}
    response = client.post('/registro', data=datos_registro, follow_redirects=True)
    assert response.status_code == 200
    assert "Formato o longitud de email/contraseña incorrecto" in response.data.decode('utf-8')

def test_registro_password_overflow(client):
    email_valido = 'test@example.com'
    password_larga = 'a' * 300  
    datos_registro = {'email': email_valido, 'password': password_larga, 'rol': 1}
    response = client.post('/registro', data=datos_registro, follow_redirects=True)
    assert response.status_code == 200
    assert "Formato o longitud de email/contraseña incorrecto" in response.data.decode('utf-8')


def test_buscar_contacto_vacio(client):
    client.post('/login', data={'email': 'test@example.com', 'password': 'correct_password'}, follow_redirects=True)
    response = client.get('/buscarContacto', query_string={'nombre': ''}, follow_redirects=True)
    
    assert response.status_code == 200
    assert "Por favor, ingrese un nombre" in response.data.decode('utf-8')

def test_buscar_contacto_tipo_dato_incorrecto(client):
    client.post('/login', data={'email': 'test@example.com', 'password': 'correct_password'}, follow_redirects=True)
    response = client.get('/buscarContacto', query_string={'nombre': 12345})

    assert response.status_code == 400
    response_data = response.get_json()
    assert "Parámetro nombre inválido" in response_data["error"]


def test_guardar_contacto_tags_overflow(client):
    client.post('/login', data={'email': 'test@example.com', 'password': 'correct_password'}, follow_redirects=True)
    datos_contacto = {
        'nombre': 'Jorge',
        'apellido': 'Diaz',
        'email': 'jorge.diaz@example.com',
        'telefono': '987654321',
        'fechaNacimiento': '1980-01-01',
        'ubicacion': 'La Plata',
        'tags': 'a' * 1000  
    }
    response = client.post('/guardar_contacto', data=datos_contacto, follow_redirects=True)
    assert response.status_code == 400
    assert "Tags demasiado largos" in response.data.decode('utf-8')


def test_guardar_contacto_ubicacion_overflow(client):
    client.post('/login', data={'email': 'test@example.com', 'password': 'correct_password'}, follow_redirects=True)
    datos_contacto = {
        'nombre': 'Carlos',
        'apellido': 'Pérez',
        'email': 'carlos.perez@example.com',
        'telefono': '987654321',
        'fechaNacimiento': '1990-07-15',
        'ubicacion': 'a' * 500, 
        'tags': 'amigo'
    }
    response = client.post('/guardar_contacto', data=datos_contacto, follow_redirects=True)
    assert response.status_code == 400
    assert "Ubicacion demasiado larga" in response.data.decode('utf-8')

