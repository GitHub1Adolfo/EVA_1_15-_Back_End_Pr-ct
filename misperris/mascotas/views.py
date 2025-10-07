from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import IntegrityError, models
from .models import Mascota, UsuarioRegistrado
import re

from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import IntegrityError, models
from .models import Mascota, UsuarioRegistrado
import re

def index(request):
    """Vista para la página principal"""
    mascotas_destacadas = Mascota.objects.all()[:4]  # Primeras 4 mascotas
    context = {
        'mascotas_destacadas': mascotas_destacadas
    }
    return render(request, 'mascotas/index2.html', context)

def galeria(request):
    """Vista que muestra todas las mascotas registradas"""
    mascotas = Mascota.objects.all()
    context = {
        'mascotas': mascotas
    }
    return render(request, 'mascotas/galeria.html', context)

def formulario(request):
    """Vista para el formulario de registro/contacto"""
    if request.method == 'POST':
        # Obtener datos del formulario
        nombres = request.POST.get('nombres', '').strip()
        apellidos = request.POST.get('apellidos', '').strip()
        correo = request.POST.get('correo', '').strip()
        usuario = request.POST.get('usuario', '').strip()
        contraseña = request.POST.get('contraseña', '').strip()
        telefono = request.POST.get('telefono', '').strip()
        
        # Validaciones
        errores = []
        
        # Validar campos obligatorios
        if not nombres:
            errores.append("El campo Nombres es obligatorio.")
        if not apellidos:
            errores.append("El campo Apellidos es obligatorio.")
        if not correo:
            errores.append("El campo Correo es obligatorio.")
        if not usuario:
            errores.append("El campo Usuario es obligatorio.")
        if not contraseña:
            errores.append("El campo Contraseña es obligatorio.")
        if not telefono:
            errores.append("El campo Teléfono es obligatorio.")
        
        # Validar formato de email
        if correo and not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', correo):
            errores.append("El formato del correo electrónico no es válido.")
        
        # Validar longitud de contraseña
        if contraseña and len(contraseña) < 6:
            errores.append("La contraseña debe tener al menos 6 caracteres.")
        
        # Validar longitud de usuario
        if usuario and len(usuario) < 3:
            errores.append("El nombre de usuario debe tener al menos 3 caracteres.")
        
        # Si hay errores, mostrarlos
        if errores:
            for error in errores:
                messages.error(request, error)
            return render(request, 'mascotas/formulario.html', {
                'nombres': nombres,
                'apellidos': apellidos,
                'correo': correo,
                'usuario': usuario,
                'telefono': telefono
            })
        
        try:
            # Crear y guardar el usuario en la base de datos
            nuevo_usuario = UsuarioRegistrado(
                nombres=nombres,
                apellidos=apellidos,
                correo=correo,
                usuario=usuario,
                contraseña=contraseña,  # Se encriptará automáticamente en el modelo
                telefono=telefono
            )
            nuevo_usuario.save()
            
            messages.success(request, f'¡Registro exitoso! Bienvenido/a {nombres}, tu cuenta ha sido creada correctamente.')
            return redirect('mascotas:formulario')
            
        except IntegrityError as e:
            # Manejar errores de duplicación (usuario o correo ya existen)
            if 'correo' in str(e):
                messages.error(request, 'Este correo electrónico ya está registrado.')
            elif 'usuario' in str(e):
                messages.error(request, 'Este nombre de usuario ya está en uso.')
            else:
                messages.error(request, 'Error al registrar usuario. Por favor, inténtelo de nuevo.')
            
            return render(request, 'mascotas/formulario.html', {
                'nombres': nombres,
                'apellidos': apellidos,
                'correo': correo,
                'usuario': usuario,
                'telefono': telefono
            })
        
        except Exception as e:
            messages.error(request, 'Ocurrió un error inesperado. Por favor, inténtelo de nuevo.')
            return render(request, 'mascotas/formulario.html', {
                'nombres': nombres,
                'apellidos': apellidos,
                'correo': correo,
                'usuario': usuario,
                'telefono': telefono
            })
    
    return render(request, 'mascotas/formulario.html')

def quienes_somos(request):
    """Vista para la página Quienes Somos"""
    return render(request, 'mascotas/quienes_somos.html')

def bienvenida(request):
    # Para simplificar, vamos a simular un usuario autenticado y otro no autenticado.
    # En una aplicación real, utilizarías el objeto 'request.user'.

    # Simulación de usuario autenticado
    user = {
        'autenticación': True,  # Cambiado a True para mostrar el mensaje de bienvenida
        'username': 'Inacapito'
    }

    # Simulación de usuario no autenticado (descomenta las siguientes líneas)
    '''
    user = {
        'autenticación': False,
        'username': ''
    }
    '''

    context = {'user': user}
    
    return render(request, 'mascotas/bienvenida.html', context)

def login(request):
    return render(request, 'mascotas/login.html')

def mostrar_frutas(request):
    frutas = [
        {'nombre': 'Manzana', 'color': 'Rojo'},
        {'nombre': 'Banana',  'color':  'Amarillo'},
        {'nombre':'Uva',  'color': 'Morado'}
    ]
     
    context = {'frutas': frutas}  # Error corregido: era {frutas: frutas}
    
    return render(request, 'mascotas/lista_frutas.html', context)

# Agregar esta función login actualizada a views.py

def login(request):
    """Vista para el login de usuarios"""
    if request.method == 'POST':
        usuario_input = request.POST.get('usuario', '').strip()
        contraseña_input = request.POST.get('contraseña', '').strip()
        recordar = request.POST.get('recordar')
        
        # Validaciones básicas
        if not usuario_input or not contraseña_input:
            messages.error(request, 'Por favor, complete todos los campos.')
            return render(request, 'mascotas/login.html', {'usuario': usuario_input})
        
        try:
            # Buscar usuario por nombre de usuario o correo
            usuario_obj = UsuarioRegistrado.objects.filter(
                models.Q(usuario=usuario_input) | models.Q(correo=usuario_input)
            ).first()
            
            if usuario_obj and usuario_obj.activo:
                # Verificar contraseña
                from django.contrib.auth.hashers import check_password
                if check_password(contraseña_input, usuario_obj.contraseña):
                    # Login exitoso
                    messages.success(request, f'¡Bienvenido/a {usuario_obj.nombres}!')
                    
                    # Aquí puedes implementar sesiones si quieres
                    # request.session['usuario_id'] = usuario_obj.id
                    # request.session['usuario_nombre'] = usuario_obj.nombres
                    
                    # Redirigir a página principal
                    return redirect('mascotas:index')
                else:
                    messages.error(request, 'Contraseña incorrecta.')
            else:
                if usuario_obj and not usuario_obj.activo:
                    messages.error(request, 'Tu cuenta está desactivada. Contacta al administrador.')
                else:
                    messages.error(request, 'Usuario no encontrado.')
            
        except Exception as e:
            messages.error(request, 'Error al procesar el login. Inténtalo de nuevo.')
        
        return render(request, 'mascotas/login.html', {'usuario': usuario_input})
    
    return render(request, 'mascotas/login.html')


def index(request):
    """Vista para la página principal"""
    mascotas_destacadas = Mascota.objects.all()[:4]  # Primeras 4 mascotas
    context = {
        'mascotas_destacadas': mascotas_destacadas
    }
    return render(request, 'mascotas/index2.html', context)

def galeria(request):
    """Vista que muestra todas las mascotas registradas"""
    mascotas = Mascota.objects.all()
    context = {
        'mascotas': mascotas
    }
    return render(request, 'mascotas/galeria.html', context)

def formulario(request):
    """Vista para el formulario de registro/contacto"""
    if request.method == 'POST':
        # Obtener datos del formulario
        nombres = request.POST.get('nombres', '').strip()
        apellidos = request.POST.get('apellidos', '').strip()
        correo = request.POST.get('correo', '').strip()
        usuario = request.POST.get('usuario', '').strip()
        contraseña = request.POST.get('contraseña', '').strip()
        telefono = request.POST.get('telefono', '').strip()
        
        # Validaciones
        errores = []
        
        # Validar campos obligatorios
        if not nombres:
            errores.append("El campo Nombres es obligatorio.")
        if not apellidos:
            errores.append("El campo Apellidos es obligatorio.")
        if not correo:
            errores.append("El campo Correo es obligatorio.")
        if not usuario:
            errores.append("El campo Usuario es obligatorio.")
        if not contraseña:
            errores.append("El campo Contraseña es obligatorio.")
        if not telefono:
            errores.append("El campo Teléfono es obligatorio.")
        
        # Validar formato de email
        if correo and not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', correo):
            errores.append("El formato del correo electrónico no es válido.")
        
        # Validar longitud de contraseña
        if contraseña and len(contraseña) < 6:
            errores.append("La contraseña debe tener al menos 6 caracteres.")
        
        # Validar longitud de usuario
        if usuario and len(usuario) < 3:
            errores.append("El nombre de usuario debe tener al menos 3 caracteres.")
        
        # Si hay errores, mostrarlos
        if errores:
            for error in errores:
                messages.error(request, error)
            return render(request, 'mascotas/formulario.html', {
                'nombres': nombres,
                'apellidos': apellidos,
                'correo': correo,
                'usuario': usuario,
                'telefono': telefono
            })
        
        try:
            # Crear y guardar el usuario en la base de datos
            nuevo_usuario = UsuarioRegistrado(
                nombres=nombres,
                apellidos=apellidos,
                correo=correo,
                usuario=usuario,
                contraseña=contraseña,  # Se encriptará automáticamente en el modelo
                telefono=telefono
            )
            nuevo_usuario.save()
            
            messages.success(request, f'¡Registro exitoso! Bienvenido/a {nombres}, tu cuenta ha sido creada correctamente.')
            return redirect('mascotas:formulario')
            
        except IntegrityError as e:
            # Manejar errores de duplicación (usuario o correo ya existen)
            if 'correo' in str(e):
                messages.error(request, 'Este correo electrónico ya está registrado.')
            elif 'usuario' in str(e):
                messages.error(request, 'Este nombre de usuario ya está en uso.')
            else:
                messages.error(request, 'Error al registrar usuario. Por favor, inténtelo de nuevo.')
            
            return render(request, 'mascotas/formulario.html', {
                'nombres': nombres,
                'apellidos': apellidos,
                'correo': correo,
                'usuario': usuario,
                'telefono': telefono
            })
        
        except Exception as e:
            messages.error(request, 'Ocurrió un error inesperado. Por favor, inténtelo de nuevo.')
            return render(request, 'mascotas/formulario.html', {
                'nombres': nombres,
                'apellidos': apellidos,
                'correo': correo,
                'usuario': usuario,
                'telefono': telefono
            })
    
    return render(request, 'mascotas/formulario.html')

def quienes_somos(request):
    """Vista para la página Quienes Somos"""
    return render(request, 'mascotas/quienes_somos.html')

def bienvenida(request):
    # Para simplificar, vamos a simular un usuario autenticado y otro no autenticado.
    # En una aplicación real, utilizarías el objeto 'request.user'.

    # Simulación de usuario autenticado
    user = {
        'autenticación': True,  # Cambiado a True para mostrar el mensaje de bienvenida
        'username': 'Inacapito'
    }

    # Simulación de usuario no autenticado (descomenta las siguientes líneas)
    '''
    user = {
        'autenticación': False,
        'username': ''
    }
    '''

    context = {'user': user}
    
    return render(request, 'mascotas/bienvenida.html', context)

def login(request):
    return render(request, 'mascotas/login.html')

def mostrar_frutas(request):
    frutas = [
        {'nombre': 'Manzana', 'color': 'Rojo'},
        {'nombre': 'Banana',  'color':  'Amarillo'},
        {'nombre':'Uva',  'color': 'Morado'}
    ]
     
    context = {'frutas': frutas}  # Error corregido: era {frutas: frutas}
    
    return render(request, 'mascotas/lista_frutas.html', context)

# Agregar esta función login actualizada a views.py

def login(request):
    """Vista para el login de usuarios"""
    if request.method == 'POST':
        usuario_input = request.POST.get('usuario', '').strip()
        contraseña_input = request.POST.get('contraseña', '').strip()
        recordar = request.POST.get('recordar')
        
        # Validaciones básicas
        if not usuario_input or not contraseña_input:
            messages.error(request, 'Por favor, complete todos los campos.')
            return render(request, 'mascotas/login.html', {'usuario': usuario_input})
        
        try:
            # Buscar usuario por nombre de usuario o correo
            usuario_obj = UsuarioRegistrado.objects.filter(
                models.Q(usuario=usuario_input) | models.Q(correo=usuario_input)
            ).first()
            
            if usuario_obj and usuario_obj.activo:
                # Verificar contraseña
                from django.contrib.auth.hashers import check_password
                if check_password(contraseña_input, usuario_obj.contraseña):
                    # Login exitoso
                    messages.success(request, f'¡Bienvenido/a {usuario_obj.nombres}!')
                    
                    # Aquí puedes implementar sesiones si quieres
                    # request.session['usuario_id'] = usuario_obj.id
                    # request.session['usuario_nombre'] = usuario_obj.nombres
                    
                    # Redirigir a página principal
                    return redirect('mascotas:index')
                else:
                    messages.error(request, 'Contraseña incorrecta.')
            else:
                if usuario_obj and not usuario_obj.activo:
                    messages.error(request, 'Tu cuenta está desactivada. Contacta al administrador.')
                else:
                    messages.error(request, 'Usuario no encontrado.')
            
        except Exception as e:
            messages.error(request, 'Error al procesar el login. Inténtalo de nuevo.')
        
        return render(request, 'mascotas/login.html', {'usuario': usuario_input})
    
    return render(request, 'mascotas/login.html')

