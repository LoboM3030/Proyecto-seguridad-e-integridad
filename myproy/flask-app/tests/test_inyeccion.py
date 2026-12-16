import pytest
from flask import url_for
from app import app, conectar_db
from werkzeug.security import generate_password_hash
import re


#def test_login_inyeccion_sql(client):
#    sql_injection_email = "' OR '1'='1"
#    datos_login = {
#        'email': sql_injection_email,
#        'password': 'cualquier_password'
#    }

#    response = client.post('/login', data=datos_login, follow_redirects=True)
#    assert response.status_code == 200
#    assert "Email o contraseña incorrectos" in response.data.decode('utf-8')


#def test_registro_inyeccion_sql(client):
#    sql_injection_email = "'; DROP TABLE users; --"
#    datos_registro = {
#        'email': sql_injection_email,
#        'password': 'password_valido',
#        'rol': 1
#    }

#    response = client.post('/registro', data=datos_registro, follow_redirects=True)
#    assert response.status_code == 200
#    assert "Formato de email invalido" in response.data.decode('utf-8')


#def test_buscar_contacto_inyeccion_sql(client):
#    login_response = client.post('/login', data={'email': 'test@example.com', 'password': 'correct_password'})
#    assert login_response.status_code == 200

#    sql_injection_nombre = "'; DROP TABLE contacts; --"
    
#    response = client.get('/buscarContacto', query_string={'nombre': sql_injection_nombre}, follow_redirects=True)
#    assert response.status_code == 200
#    assert "No se encontraron contactos" in response.get_data(as_text=True)


#def test_guardar_contacto_inyeccion_sql(client):
#    client.post('/login', data={'email': 'admin@example.com', 'password': 'correct_password'})

#    sql_injection_nombre = "'; DROP TABLE contacts; --"
#    datos_contacto_inyectado = {
#        'nombre': sql_injection_nombre,
#        'apellido': 'Perez',
#        'email': 'tian.perez@example.com',
#        'telefono': '987654321',
#        'fechaNacimiento': '1990-06-30',
#        'ubicacion': 'Santiago',
#        'tags': 'amigo'
#    }
    
#    response = client.post(url_for('agendaContacto'), data=datos_contacto_inyectado, follow_redirects=True)
#    assert response.status_code == 200
#    assert 'El contacto no se pudo guardar' in response.data.decode('utf-8')
