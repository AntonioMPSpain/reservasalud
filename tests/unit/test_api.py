"""Pruebas unitarias de la capa HTTP con la app montada sobre dobles (sin Docker)."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from citas_api.api.app import Dependencias, crear_app
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria

AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def cliente_memoria(espia):
    app = crear_app(Dependencias(RepositorioEnMemoria(), espia, RelojFijo(AHORA)))
    with TestClient(app) as cliente:
        yield cliente


def test_salud_devuelve_ok(cliente_memoria):
    r = cliente_memoria.get("/salud")

    assert r.status_code == 200
    assert r.json() == {"estado": "ok"}


def test_especialidades_devuelve_catalogo(cliente_memoria):
    r = cliente_memoria.get("/especialidades")

    assert r.status_code == 200
    assert len(r.json()) == 3


def test_cancelar_inexistente_traduce_a_404(cliente_memoria):
    r = cliente_memoria.delete("/citas/999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_reservar_invalido_traduce_a_422(cliente_memoria):
    r = cliente_memoria.post(
        "/citas",
        json={
            "paciente": "Paciente Uno",
            "telefono": "600111222",
            "especialidad": "traumatologia",
            "inicio": LUNES_10,
        },
    )

    assert r.status_code == 422
    assert r.json() == {"detail": "Especialidad desconocida"}


def test_sin_disponibilidad_traduce_a_409(cliente_memoria):
    cuerpo = {
        "paciente": "Paciente",
        "telefono": "600111222",
        "especialidad": "dermatologia",
        "inicio": LUNES_10,
    }
    assert cliente_memoria.post("/citas", json=cuerpo).status_code == 201
    assert cliente_memoria.post("/citas", json=cuerpo).status_code == 201

    r = cliente_memoria.post("/citas", json=cuerpo)

    assert r.status_code == 409
    assert r.json() == {"detail": "No hay profesionales libres"}


def test_flujo_reservar_historial_y_cancelar_sin_docker(cliente_memoria, espia):
    creada = cliente_memoria.post(
        "/citas",
        json={
            "paciente": "Paciente Uno",
            "telefono": "600 111 222",
            "especialidad": "cardiologia",
            "inicio": LUNES_10,
        },
    )
    assert creada.status_code == 201
    cita_id = creada.json()["id"]

    hist = cliente_memoria.get("/pacientes/600 111 222/citas")
    assert hist.status_code == 200
    assert len(hist.json()) == 1
    assert hist.json()[0]["estado"] == "activa"

    borrada = cliente_memoria.delete(f"/citas/{cita_id}")
    assert borrada.status_code == 204
    assert [asunto for _, asunto, _ in espia.enviados] == ["Cita confirmada", "Cita cancelada"]
