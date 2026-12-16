# 🛡️ Wolf Record — Seguridad, Integridad y Hardening en Flask

Análisis de seguridad, detección de vulnerabilidades y aplicación de medidas de **hardening** sobre una aplicación web desarrollada en **Python con Flask**. El proyecto documenta cómo identificar riesgos en el código y fortalecer tanto la lógica de la aplicación como la configuración del servidor.

---

## 🔍 Vulnerabilidades detectadas y mitigaciones propuestas

* **Validación inconsistente de roles:** rutas sensibles que no verificaban de forma uniforme los permisos del usuario antes de acceder o modificar recursos.
  * *Solución:* incorporar controles explícitos de autorización por rol en cada ruta protegida.
* **Clave secreta débil (`JWT_SECRET_KEY`):** uso de una clave corta y predecible expuesta a ataques de fuerza bruta sobre tokens JWT.
  * *Solución:* utilizar claves robustas y gestionarlas mediante variables de entorno.
* **Validación básica de formularios:** controles insuficientes sobre las entradas del usuario con riesgo de datos malformados o inyección.
  * *Solución:* emplear librerías especializadas de validación y normalización como `WTForms` o `Marshmallow`.
* **Exposición de información sensible en logs:** registro excesivo de datos de peticiones (encabezados o cuerpos) y uso de niveles de detalle altos.
  * *Solución:* sanitizar lo que se registra y diferenciar niveles de log (`INFO` para operación general y `DEBUG` únicamente en desarrollo).

---

## 🔒 Medidas de Hardening implementadas

* **Cifrado en tránsito (HTTPS / SSL):** configuración de certificados (`server-cert.pem` y `server-key.pem`) para proteger la confidencialidad e integridad de las comunicaciones entre cliente y servidor.
* **Prevención de Inyección SQL:** reemplazo de concatenaciones por consultas parametrizadas (`cursor.execute("SELECT * FROM users WHERE email = %s", (email,))`).
* **Protección de cookies de sesión:** refuerzo mediante los atributos `SESSION_COOKIE_SECURE=True`, `SESSION_COOKIE_HTTPONLY=True` y `SESSION_COOKIE_SAMESITE='Lax'`.
* **Manejo seguro de errores:** captura personalizada de errores HTTP (como `404`) para evitar filtrar trazas o detalles técnicos al usuario y registrar el incidente en el log.
* **Trazabilidad y monitoreo:** registro estructurado de eventos clave de autenticación y peticiones mediante `logging`.
