
function consultar() {
 
    mostrarNotificacion('Consulta de contactos', 'info');
}

function agregar() {
    mostrarNotificacion('Agregando un nuevo contacto...', 'info');
    
    window.location.href = "/agregar_contacto";
}

function eliminar(button) {
    var id = button.getAttribute('data-id');
    if (confirm('¿Estás seguro de eliminar este contacto?')) {
        window.location.href = "/eliminar_contacto/" + id;
    }
}

function modificar(button) {
    const contactoId = button.getAttribute('data-id');
    
    fetch(`/contactos/${contactoId}/editar`)
        .then(response => response.json())
        .then(data => {
            document.getElementById('contactId').value = data.id;
            document.getElementById('modNombre').value = data.nombre;
            document.getElementById('modApellido').value = data.apellido;
            document.getElementById('modEmail').value = data.email;
            document.getElementById('modTelefono').value = data.telefono;
            document.getElementById('modFechaNacimiento').value = data.fecha_nacimiento;
            document.getElementById('modUbicacion').value = data.ubicacion;
            
            const tags = data.tags.split(','); 
            const tagOptions = document.getElementById('modTags').options;
            for (let i = 0; i < tagOptions.length; i++) {
                if (tags.includes(tagOptions[i].value)) {
                    tagOptions[i].selected = true;
                }
            }
        })
        .catch(error => console.log('Error al cargar los datos:', error));
}


function modificar(contacto) {
    const contactoId = contacto.getAttribute('data-id');
    console.log("Modificando contacto con ID:", contactoId);
    window.location.href = `/modificarContacto/${contactoId}`;
}


function imprimir() {
    window.print();
}

function mostrarNotificacion(mensaje, tipo) {
    const notificacion = document.createElement('div');
    notificacion.classList.add('notificacion', tipo); 
    notificacion.innerText = mensaje;

    document.body.appendChild(notificacion);
    setTimeout(() => {
        notificacion.remove();
    }, 3000); 
}
