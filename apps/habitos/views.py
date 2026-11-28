from datetime import date

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render, redirect, get_object_or_404

from .forms import FormularioHabito, FormularioLogin
from .models import Habito, Categoria, Registro


# ---------- Cuentas de usuario ----------

def iniciar_sesion(request):
    form = FormularioLogin(request.POST or None)
    contexto = {'mensaje': None, 'form': form, 'boton': 'Entrar'}
    if request.POST and form.is_valid():
        # authenticate devuelve el usuario si los datos son correctos, si no devuelve None
        usuario = authenticate(**form.cleaned_data)
        if usuario is not None:
            login(request, usuario)
            return redirect('habitos:lista-habitos')
        else:
            contexto['mensaje'] = 'Usuario o contraseña incorrecta'
    return render(request, 'habitos/iniciar_sesion.html', contexto)


def registrarse(request):
    # usamos el formulario para crear usuarios que ya viene con Django
    form = UserCreationForm(request.POST or None)
    if request.POST and form.is_valid():
        usuario = form.save()
        login(request, usuario)  # queda con la sesión iniciada al tiro
        return redirect('habitos:lista-habitos')
    return render(request, 'habitos/registro_usuario.html', {'form': form, 'boton': 'Crear cuenta'})


@login_required
def cerrar_sesion(request):
    logout(request)
    return redirect('habitos:iniciar-sesion')


# ---------- CRUD de hábitos ----------
# @login_required hace que solo se pueda entrar con sesión iniciada

@login_required
def lista_habitos(request):
    # READ: solo los hábitos del usuario que inició sesión
    habitos = Habito.objects.filter(usuario=request.user)
    return render(request, 'habitos/lista_habitos.html', {'habitos': habitos})


@login_required
def detalle_habito(request, pk):
    # busca el hábito; si no existe o es de otro usuario muestra error 404
    habito = get_object_or_404(Habito, pk=pk, usuario=request.user)
    registros = habito.registro_set.all()[:7]  # los últimos 7 registros
    return render(request, 'habitos/detalle_habito.html', {'habito': habito, 'registros': registros})


@login_required
def crear_habito(request):
    # CREATE
    form = FormularioHabito(request.POST or None)
    if request.POST and form.is_valid():
        habito = form.save(commit=False)  # todavía no se guarda en la base de datos
        habito.usuario = request.user     # le ponemos el dueño
        habito.save()                     # ahora sí se guarda
        return redirect('habitos:lista-habitos')
    return render(request, 'habitos/formulario_habito.html',
                  {'form': form, 'titulo': 'Nuevo hábito', 'boton': 'Guardar'})


@login_required
def editar_habito(request, pk):
    # UPDATE: el formulario se llena con los datos del hábito (instance)
    habito = get_object_or_404(Habito, pk=pk, usuario=request.user)
    form = FormularioHabito(request.POST or None, instance=habito)
    if request.POST and form.is_valid():
        form.save()
        return redirect('habitos:lista-habitos')
    return render(request, 'habitos/formulario_habito.html',
                  {'form': form, 'titulo': 'Editar hábito', 'boton': 'Guardar cambios'})


@login_required
def eliminar_habito(request, pk):
    # DELETE: primero se muestra una página para confirmar
    # y solo se borra cuando se aprieta el botón (POST)
    habito = get_object_or_404(Habito, pk=pk, usuario=request.user)
    if request.method == 'POST':
        habito.delete()
        return redirect('habitos:lista-habitos')
    return render(request, 'habitos/confirmar_eliminar.html', {'habito': habito})


@login_required
def registrar_habito(request, pk):
    # marca el hábito como cumplido hoy; si ya estaba marcado, lo desmarca
    habito = get_object_or_404(Habito, pk=pk, usuario=request.user)
    if request.method == 'POST':
        registro = Registro.objects.filter(habito=habito, fecha=date.today()).first()
        if registro:
            registro.delete()
        else:
            Registro.objects.create(habito=habito, fecha=date.today())
    return redirect('habitos:lista-habitos')


# ---------- Categorías ----------

@login_required
def lista_categorias(request):
    # las categorías se crean desde /admin, aquí solo se listan (igual que el ejemplo)
    categorias = Categoria.objects.all()
    return render(request, 'habitos/categorias/lista_categorias.html', {'categorias': categorias})
