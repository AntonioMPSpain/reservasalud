"""Pruebas de caracterización de cancelación, historial y especialidades (Paso E.4)."""

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cancelar_con_antelacion_devuelve_204_y_envia_sms(cliente, buzon_sms):
    inicio = dia_laborable(dias_vista=7, hora=10)
    cita_id = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat())).json()["id"]
    buzon_sms.limpiar()

    r = cliente.delete(f"/citas/{cita_id}")

    assert r.status_code == 204
    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["para"] == "34600111222@sms.reservasalud.test"
    assert sms[0]["asunto"] == "Cita cancelada"
    assert sms[0]["texto"] == (
        f"ReservaSalud: se ha cancelado su cita de dermatologia del {inicio:%d/%m/%Y}"
        f" a las {inicio:%H:%M}. Ref. {cita_id}"
    )


def test_cancelar_dos_veces_devuelve_409(cliente):
    cita_id = cliente.post("/citas", json=solicitud()).json()["id"]
    assert cliente.delete(f"/citas/{cita_id}").status_code == 204

    r = cliente.delete(f"/citas/{cita_id}")

    assert r.status_code == 409
    assert r.json() == {"detail": "La cita ya estaba cancelada"}


def test_cancelar_inexistente_devuelve_404(cliente):
    r = cliente.delete("/citas/99999")

    assert r.status_code == 404
    assert r.json() == {"detail": "La cita no existe"}


def test_cancelar_libera_el_hueco(cliente):
    inicio = dia_laborable(dias_vista=7, hora=11).isoformat()
    primera = cliente.post("/citas", json=solicitud(inicio=inicio)).json()
    cliente.post("/citas", json=solicitud(paciente="Paciente Dos", inicio=inicio))
    assert cliente.delete(f"/citas/{primera['id']}").status_code == 204

    r = cliente.post("/citas", json=solicitud(paciente="Paciente Tres", inicio=inicio))

    assert r.status_code == 201
    assert r.json()["profesional"] == "Dr. Pablo Santos"


def test_historial_ordenado_por_fecha_y_con_estado(cliente):
    tarde = dia_laborable(dias_vista=10, hora=12).isoformat()
    pronto = dia_laborable(dias_vista=7, hora=9).isoformat()
    c_tarde = cliente.post("/citas", json=solicitud(inicio=tarde)).json()
    c_pronto = cliente.post("/citas", json=solicitud(inicio=pronto)).json()
    assert cliente.delete(f"/citas/{c_pronto['id']}").status_code == 204

    r = cliente.get("/pacientes/+34600111222/citas")

    assert r.status_code == 200
    citas = r.json()
    assert len(citas) == 2
    assert [c["id"] for c in citas] == [c_pronto["id"], c_tarde["id"]]
    assert [c["inicio"] for c in citas] == [pronto, tarde]
    assert [c["estado"] for c in citas] == ["cancelada", "activa"]


def test_historial_paciente_sin_citas_devuelve_lista_vacia(cliente):
    r = cliente.get("/pacientes/699999999/citas")

    assert r.status_code == 200
    assert r.json() == []


def test_especialidades_devuelve_tres_con_duracion(cliente):
    r = cliente.get("/especialidades")

    assert r.status_code == 200
    assert r.json() == [
        {"especialidad": "cardiologia", "duracion_min": 45},
        {"especialidad": "dermatologia", "duracion_min": 30},
        {"especialidad": "medicina_general", "duracion_min": 30},
    ]
