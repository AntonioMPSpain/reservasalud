"""Pruebas unitarias de los casos de uso: sin base de datos, sin red, sin reloj real."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import CancelarCita, ConsultarHistorial, ReservarCita
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    DatosNoValidos,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"
LUNES_10_DT = datetime(2026, 11, 30, 10, 0)


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reservar(repo, espia):
    return ReservarCita(repo, espia, RelojFijo(AHORA))


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)

    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    assert reservar("B", "600111333", "dermatologia", LUNES_10).profesional.id == 5


def test_sin_profesionales_libres_lanza_error_y_no_envia_sms(reservar, espia):
    reservar("A", "600111222", "dermatologia", LUNES_10)
    reservar("B", "600111333", "dermatologia", LUNES_10)
    espia.enviados.clear()

    with pytest.raises(SinDisponibilidad, match="No hay profesionales libres"):
        reservar("C", "600111444", "dermatologia", LUNES_10)

    assert espia.enviados == []


def test_reserva_datos_no_validos_lanza_error_sin_sms(reservar, espia):
    with pytest.raises(DatosNoValidos, match="Especialidad desconocida"):
        reservar("Paciente Uno", "600111222", "traumatologia", LUNES_10)

    assert espia.enviados == []


def test_cancelar_cita_inexistente_lanza_error(repo, espia):
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))

    with pytest.raises(CitaNoEncontrada, match="La cita no existe"):
        cancelar(999)

    assert espia.enviados == []


def test_cancelar_cita_pasada_lanza_error(repo, espia, reservar):
    cita = reservar("Paciente Uno", "600111222", "dermatologia", LUNES_10)
    espia.enviados.clear()
    cancelar_despues = CancelarCita(repo, espia, RelojFijo(LUNES_10_DT + timedelta(minutes=1)))

    with pytest.raises(OperacionNoPermitida, match="La cita ya ha pasado"):
        cancelar_despues(cita.id)

    assert espia.enviados == []


def test_cancelar_cita_ya_cancelada_lanza_error(repo, espia, reservar):
    cita = reservar("Paciente Uno", "600111222", "dermatologia", LUNES_10)
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))
    cancelar(cita.id)
    espia.enviados.clear()

    with pytest.raises(OperacionNoPermitida, match="La cita ya estaba cancelada"):
        cancelar(cita.id)

    assert espia.enviados == []


@pytest.mark.parametrize(
    "antelacion",
    [
        timedelta(hours=24, minutes=1),  # justo por encima del límite: se permite
        timedelta(hours=24),  # en el límite exacto (< 24 h): se permite
    ],
    ids=["24h01m", "24h00m"],
)
def test_cancelar_con_al_menos_24h_se_permite(repo, espia, reservar, antelacion):
    cita = reservar("Paciente Uno", "600111222", "dermatologia", LUNES_10)
    espia.enviados.clear()
    cancelar = CancelarCita(repo, espia, RelojFijo(LUNES_10_DT - antelacion))

    cancelar(cita.id)

    assert repo.obtener(cita.id).estado == "cancelada"
    assert espia.enviados == [
        (
            "600111222",
            "Cita cancelada",
            "ReservaSalud: se ha cancelado su cita de dermatologia"
            " del 30/11/2026 a las 10:00. Ref. 1",
        )
    ]


def test_cancelar_con_23h59m_se_rechaza_sin_sms(repo, espia, reservar):
    cita = reservar("Paciente Uno", "600111222", "dermatologia", LUNES_10)
    espia.enviados.clear()
    cancelar = CancelarCita(repo, espia, RelojFijo(LUNES_10_DT - timedelta(hours=23, minutes=59)))

    with pytest.raises(OperacionNoPermitida, match="24 horas"):
        cancelar(cita.id)

    assert repo.obtener(cita.id).estado == "activa"
    assert espia.enviados == []


def test_consultar_historial_normaliza_espacios_y_ordena(repo, reservar):
    reservar("Paciente Uno", "600 111 222", "cardiologia", "2026-12-01T11:00:00")
    reservar("Paciente Uno", "600111222", "dermatologia", LUNES_10)

    historial = ConsultarHistorial(repo)("600 111 222")

    assert [c.especialidad for c in historial] == ["dermatologia", "cardiologia"]
