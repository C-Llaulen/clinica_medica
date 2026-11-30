
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from .models import Paciente
from .forms import PacienteCrearForm, PacienteEditarForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect('listar_pacientes')

    return render(request, 'pacientes/login.html')


@login_required
def listar_pacientes(request):
    pacientes = Paciente.objects.all()

    return render(
        request,
        'pacientes/listar.html',
        {'pacientes': pacientes}
    )


@login_required
def crear_paciente(request):
    if request.method == 'POST':
        form = PacienteCrearForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('listar_pacientes')
    else:
        form = PacienteCrearForm()

    return render(
        request,
        'pacientes/crear.html',
        {'form': form}
    )


@login_required
def editar_paciente(request, pk):
    paciente = get_object_or_404(Paciente, pk=pk)

    if request.method == 'POST':
        form = PacienteEditarForm(
            request.POST,
            instance=paciente
        )

        if form.is_valid():
            form.save()
            return redirect('listar_pacientes')
    else:
        form = PacienteEditarForm(instance=paciente)

    return render(
        request,
        'pacientes/editar.html',
        {'form': form, 'paciente': paciente}
    )


@login_required
def eliminar_paciente(request, pk):
    paciente = get_object_or_404(Paciente, pk=pk)

    if request.method == 'POST':
        paciente.delete()
        return redirect('listar_pacientes')

    return render(
        request,
        'pacientes/eliminar.html',
        {'paciente': paciente}
    )
