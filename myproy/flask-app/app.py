from flask import Flask, jsonify, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
import mysql.connector
import os
import re
import logging
from datetime import datetime, timedelta
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity


app = Flask(__name__)
app.config['JWT_SECRET_KEY'] = 'super-secret' 
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)
app.secret_key = 'Proyecto'  
jwt = JWTManager(app)

@app.before_request
def before_request():
    """ Registrar el tiempo antes de procesar la solicitud """
    request.start_time = datetime.now()

@app.after_request
def after_request(response):
    """ Registrar el tiempo después de procesar la solicitud """
    if hasattr(request, 'start_time'):
        duration = datetime.now() - request.start_time
        app.logger.info("Consulta: {request.method} {request.url} Tiempo de respuesta: {duration.total_seconds()} segundos")
    
    return response

logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s',
                    handlers=[
                        logging.FileHandler('app.log', 'w', 'utf-8'),
                        logging.StreamHandler()  
                    ])
  
logger = logging.getLogger()
login_manager = LoginManager()
login_manager.init_app(app)


def conectar_db():
    db_config = {
        'host': os.getenv('MYSQL_HOST', 'localhost'),
        'user': os.getenv('MYSQL_USER', 'root'),
        'password': os.getenv('MYSQL_PASSWORD', 'my-secret-pw'),
        'database': os.getenv('MYSQL_DB', 'mydatabase'),
    }
    conn = mysql.connector.connect(**db_config)
    return conn


class User(UserMixin):
    def __init__(self, id, email, role_id):
        self.id = id
        self.email = email
        self.role_id = role_id

@login_manager.user_loader
def load_user(user_id):
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    if user:
        return User(user[0], user[1], user[3])  
    return None

@app.before_request
def log_request_info():
    """Función para loguear información de la petición antes de procesarla"""
    logger.info(f"Request Method: {request.method}")
    logger.info(f"Request URL: {request.url}")
    logger.info(f"Request Headers: {request.headers}")
    if request.method == 'POST':
        logger.info(f"Request Body: {request.get_data()}")

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/user/<int:user_id>')
@login_required
def show_user_profile(user_id):
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if user:
        return render_template('index.html', user=user)
    else:
        logger.warning(f"Usuario con ID {user_id} no encontrado.")
        return 'Usuario no encontrado', 404

@app.errorhandler(401)
def unauthorized(e):
    logger.warning(f"Acceso no autorizado: {request.url}")
    return 'Debe iniciar sesión para acceder a esta página', 401

@app.errorhandler(404)
def not_found(e):
    logger.error(f"Página no encontrada: {request.url}")
    return 'Usuario no encontrado', 404

@app.errorhandler(500)
def internal_error(e):
    logger.error(f"Error interno del servidor: {str(e)} en la URL: {request.url}")
    return 'Error interno en el servidor', 500


@app.route('/login', methods=['GET', 'POST'])
def login():
    logger.info("Iniciando sesión.")
    
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if len(email) > 254 or len(password) > 128:
            flash("Formato o longitud de email/contraseña incorrecto", 'danger')
            return render_template('login.html'), 200  
        
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            flash("Formato de email incorrecto", 'danger')
            return render_template('login.html'), 200

        conn = conectar_db()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        
        logger.info(f"Intento de login con email: {email}")
        cursor.close()
        conn.close()

        if user and check_password_hash(user[2], password):  
            user_role = user[3]  
            
            if user_role == 3:
                flash('Acceso permitido a lectura', 'success')
                logger.info(f"Usuario {email} tiene acceso de lectura.")
                return render_template('lectura_permiso.html')
            access_token = create_access_token(identity=user[0])
            session['access_token'] = access_token
            
            login_user(User(user[0], user[1], user[3]))
            flash('Inicio de sesión exitoso', 'success')
            logger.info(f"Usuario {email} autenticado con éxito.")
            
            return redirect(url_for('buscar_contacto'))  
        else:
            flash('Credenciales incorrectas', 'danger')
            logger.warning(f"Credenciales incorrectas para el usuario {email}.")
            return render_template('login.html'), 200  
    return render_template('login.html')


@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        email = request.form['email']  
        password = request.form['password']
        role_id = request.form['rol']  

        conn = conectar_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()

        if len(email) > 254 or len(password) > 128:
            flash("Formato o longitud de email/contraseña incorrecto", 'danger')
            return render_template('registro.html', error="Formato o longitud de email/contraseña incorrecto")

        if not email or not password:
            flash("Por favor, complete todos los campos.", 'danger')
            return redirect(url_for('registro'))
        
        if user:
            flash("Este email ya está registrado.", 'danger')
            return redirect(url_for('registro'))
        
        email_regex = r'^[\w\.-]+@[\w\.-]+\.\w+$'  
        if not re.match(email_regex, email):
            flash("Formato de email invalido", "error")
            return redirect(url_for('registro'))
        
        hashed_password = generate_password_hash(password)
        conn = conectar_db()
        cursor = conn.cursor()

        try:
            cursor.execute("INSERT INTO users (email, password, role_id) VALUES (%s, %s, %s)", 
                           (email, hashed_password, role_id))
            conn.commit()
            flash('Registro exitoso. Por favor, inicia sesión.', 'success')
            logger.info(f"Nuevo usuario registrado con email: {email}")
            return redirect(url_for('login'))
        except mysql.connector.Error as err:
            flash(f"Error en el registro: {err}", 'danger')
            logger.error(f"Error al registrar usuario {email}: {err}")
        
        cursor.close()
        conn.close()

    return render_template('registro.html')


@app.route('/buscarContacto', methods=['GET', 'POST'])
#@login_required
def buscar_contacto():
    nombre = request.args.get('nombre', '')
    apellido = request.args.get('apellido', '')
    email = request.args.get('email', '')
    telefono = request.args.get('telefono', '')

    if nombre and not re.match("^[A-Za-zÁáÉéÍíÓóÚúÑñ]+$", str(nombre)):

        return jsonify({"error": "Parámetro nombre inválido"}), 400

    if email and not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        flash("Parámetro email inválido", "danger")
        return render_template('buscarContacto.html', contactos=[])

    if telefono and not re.match("^[0-9]{10}$", telefono):  
        flash("Parámetro teléfono inválido", "danger")
        return render_template('buscarContacto.html', contactos=[])

    if nombre == '':
        flash("Por favor, ingrese un nombre", "warning")
        return render_template('buscarContacto.html', contactos=[])
    conn = conectar_db()
    cursor = conn.cursor()

    query = "SELECT * FROM contacts WHERE 1=1"
    params = []

    if nombre:
        query += " AND nombre LIKE %s"
        params.append(f"%{nombre}%")
    if apellido:
        query += " AND apellido LIKE %s"
        params.append(f"%{apellido}%")
    if email:
        query += " AND email LIKE %s"
        params.append(f"%{email}%")
    if telefono:
        query += " AND telefono LIKE %s"
        params.append(f"%{telefono}%")

    cursor.execute(query, tuple(params))
    contactos = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('buscarContacto.html', contactos=contactos)


@app.route('/guardar_contacto', methods=['POST'])
@login_required
def guardar_contacto():
    if request.method == 'POST':
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        email = request.form['email']
        telefono = request.form['telefono']
        fecha_nacimiento = request.form['fechaNacimiento']
        ubicacion = request.form['ubicacion']
        tags = request.form['tags']

        if not nombre or not apellido or not email or not telefono or not fecha_nacimiento or not ubicacion:
            flash('Todos los campos son obligatorios.', 'error')
            return redirect(url_for('agenda_contacto'))
        
        if len(nombre) > 50:
            return jsonify({'mensaje': 'El campo "nombre" excede la longitud máxima permitida.'}), 400
        
        if len(tags) > 100:
            return jsonify({'mensaje': 'Tags demasiado largos'}), 400
        
        if len(ubicacion) > 100:
            return jsonify({'mensaje': 'Ubicacion demasiado larga'}), 400
        
        if not fecha_nacimiento:
            return jsonify({"error": "Fecha de nacimiento requerida"}), 400
    
        telefono_limpio = ''.join(filter(str.isdigit, telefono))  

        if len(telefono_limpio) == 0 or not telefono_limpio.isdigit():
            flash('El número no debe contener letras ni otros caracteres', 'error')
            return redirect(url_for('agenda_contacto'))

        conn = conectar_db()
        cursor = conn.cursor()

        query = '''INSERT INTO contacts (nombre, apellido, email, telefono, fechaNacimiento, ubicacion, tags)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)'''
        cursor.execute(query, (nombre, apellido, email, telefono, fecha_nacimiento, ubicacion, tags))
        conn.commit()

        cursor.close()
        conn.close()

        flash('Contacto guardado exitosamente.', 'success')
        logger.info(f"Nuevo contacto guardado: {nombre} {apellido} ({email})")
        return redirect(url_for('agenda_contacto'))


@app.route('/agendaContacto')
@login_required
def agenda_contacto():
    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM contacts")
    contactos = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('agendaContacto.html', contactos=contactos)

@app.route('/eliminar_contacto/<int:id_contacto>', methods=['GET'])
@login_required
def eliminar_contacto(id_contacto):
    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM contacts WHERE id = %s", (id_contacto,))
    conn.commit()

    cursor.close()
    conn.close()

    flash('Contacto eliminado correctamente.', 'success')
    return redirect(url_for('agenda_contacto'))  


@app.route('/modificarContacto/<int:id_contacto>', methods=['GET', 'POST'])
@login_required
def modificarContacto(id_contacto):
    conn = conectar_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM contacts WHERE id = %s", (id_contacto,))
    contacto = cursor.fetchone()

    if request.method == 'POST':
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        email = request.form['email']
        telefono = request.form['telefono']
        fecha_nacimiento = request.form['fechaNacimiento']
        ubicacion = request.form['ubicacion']
        tags = request.form.getlist('tags') 
        
        tags = ','.join(tags)

        query = '''UPDATE contacts SET nombre = %s, apellido = %s, email = %s, telefono = %s, 
                   fechaNacimiento = %s, ubicacion = %s, tags = %s WHERE id = %s'''
        cursor.execute(query, (nombre, apellido, email, telefono, fecha_nacimiento, ubicacion, tags, id_contacto))
        conn.commit()

        cursor.close()
        conn.close()

        flash('Contacto actualizado exitosamente.', 'success')
        return redirect(url_for('agenda_contacto'))

    return render_template('modificarContacto.html', contacto=contacto)

#@app.route('/logout', methods=['POST'])
#@jwt_required()
#def logout():
#    return jsonify({"message": "Has cerrado sesión exitosamente."}), 200

@app.route('/logout')
def logout():
    logger.info(f"Usuario {current_user.email} Ha cerrado sesión exitosamente..")
    
    response = redirect(url_for('login'))
    response.delete_cookie('access_token')  

    flash('Has cerrado sesión exitosamente.', 'success')
    return response


@app.route('/data')
def data():
    conn = conectar_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM my_table")  
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(rows)

#if __name__ == '__main__':
#    app.run(host='0.0.0.0', port=5000)  


if __name__ == '__main__':
     app.run(host='0.0.0.0',port=5000,                 
    ssl_context=('server-cert.pem', 'server-key.pem') 
    )
