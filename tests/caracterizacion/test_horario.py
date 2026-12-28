"""Pruebas de caracterización del horario (Paso E.3): partición de equivalencia y valores límite."""

from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


@pytest.mark.parametrize(
    ("hora", "minuto", "estado_esperado", "detalle_esperado"),
    [
        (7, 45, 422, "Fuera del horario de consulta"),
        (8, 0, 201, None),
        (8, 15, 201, None),
        (10, 10, 422, "Las citas empiezan cada 15 minutos"),
        (19, 15, 201, None),
        (19, 30, 201, None),
        (19, 45, 422, "Fuera del horario de consulta"),
    ],
    ids=["07:45", "08:00", "08:15", "10:10", "19:15", "19:30", "19:45"],
)
def test_limites_y_clases_horario(cliente, hora, minuto, estado_esperado, detalle_esperado):
    inicio = dia_laborable(hora=hora, minuto=minuto)

    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))

    assert r.status_code == estado_esperado
    if detalle_esperado is not None:
        assert r.json() == {"detail": detalle_esperado}


@pytest.mark.parametrize("dia_semana", [5, 6], ids=["sabado", "domingo"])
def test_fin_de_semana_devuelve_422(cliente, dia_semana):
    base = dia_laborable(dias_vista=14, hora=10, minuto=0)
    fecha = base + timedelta(days=dia_semana - base.weekday())

    r = cliente.post("/citas", json=solicitud(inicio=fecha.isoformat()))

    assert r.status_code == 422
    assert r.json() == {"detail": "La consulta no abre en fin de semana"}


def test_cardiologia_a_las_1930_termina_a_las_2015_y_se_acepta(cliente):
    # Comportamiento actual: la API solo valida que el inicio no pase de las 19:30,
    # así que acepta una cita de cardiología (45 min) que acaba a las 20:15.
    inicio = dia_laborable(hora=19, minuto=30)

    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )

    assert r.status_code == 201
    assert r.json()["fin"] == inicio.replace(hour=20, minute=15).isoformat()
