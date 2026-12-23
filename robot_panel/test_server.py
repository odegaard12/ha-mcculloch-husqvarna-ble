"""Pruebas del servidor del panel: lista blanca de órdenes, PIN y sesiones. Ejecutar: python ha_app/test_server.py"""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

from aiohttp.test_utils import TestClient, TestServer

os.environ.update({"APP_PIN": "4321", "HA_TOKEN": "x", "HA_URL": "http://127.0.0.1:9", "ROBOT_PREFIX": "robot_cortacesped"})
sys.path.insert(0, str(Path(__file__).parent))
import server  # noqa: E402

server.HERE = Path(tempfile.mkdtemp())  # .app_secret de usar y tirar
(server.HERE / "robot").mkdir()


async def main():
    # historial: el robot se queda sin conexión a medio cortar; ese tramo no cuenta como «cortando»
    T = "2026-11-10T%02d:00:00+00:00"
    got = server.cut_offline([{"t": T % 9, "v": "mowing"}, {"t": T % 20, "v": "parked"}],
                             [{"t": T % 8, "v": "mowing"}, {"t": T % 11, "v": "unavailable"}, {"t": T % 19, "v": "mowing"}])
    assert got == [{"t": T % 9, "v": "mowing"}, {"t": T % 11, "v": "unavailable"}, {"t": T % 19, "v": "mowing"},
                   {"t": T % 20, "v": "parked"}], got
    assert server.cut_offline([{"t": T % 9, "v": "mowing"}], []) == [{"t": T % 9, "v": "mowing"}]  # sin cortacésped: tal cual
    # avisos al cumplirse el plazo: los de plazo fijo (avería, vuelco...) basta con que sigan activos;
    # los «sin conexión» solo cuando ya no falta nada
    from push import _due
    assert _due("landroid:averia", True, 120) and _due("robot_cortacesped:volcado", True, 30)
    assert not _due("landroid:averia", False, 120)
    assert _due("landroid:sin_conexion_1", True, 0.5) and not _due("landroid:sin_conexion_1", True, 3600)
    # receptor Bluetooth: solo sus sensores, nunca botones ni otras entidades; sin prefijo, nada
    st = [{"entity_id": e} for e in ("sensor.rx_senal_wifi", "binary_sensor.rx_estado", "button.rx_reiniciar", "sensor.rxotro_x", "sensor.otra")]
    assert [s["entity_id"] for s in server.proxy_states(st, "rx")] == ["sensor.rx_senal_wifi", "binary_sensor.rx_estado"]
    assert server.proxy_states(st, "") == []
    async with TestClient(TestServer(server.make_app())) as c:
        r = await c.post("/api/servicio", json={})
        assert r.status == 401, "sin sesión no se entra"
        # salud: sin PIN, sin datos; 503 porque aquí no hay HA
        r = await c.get("/api/salud")
        assert r.status == 503 and await r.json() == {"ok": True, "ha": False}
        # cabeceras de seguridad en todo
        for path in ("/", "/api/sesion"):
            h = (await c.get(path)).headers
            assert "frame-ancestors 'self'" in h.get("Content-Security-Policy", ""), path
            assert h.get("X-Content-Type-Options") == "nosniff", path
            assert "unsafe-inline" not in h["Content-Security-Policy"].split("style-src")[0], path
            assert h.get("X-Robots-Tag") == "noindex, nofollow", path
        # la página de verdad: cada script lleva su huella y no queda ninguno en atributos (no arrancaría)
        import re
        real = (Path(__file__).parent / "robot" / "index.html").read_text(encoding="utf-8")
        assert server.csp(real).count("'sha256-") == real.count("<script>") == 2
        assert not re.search(r"<[^>]*\son(click|error|load|input|change|submit)=", real)
        r = await c.get("/api/historial?d=999")
        assert r.status == 401  # sin sesión ni con parámetros raros
        # versión: sin sesión (la app la mira para recargarse); avisos: con sesión, y la copia entre Pis firmada
        r = await c.get("/api/version")
        assert r.status == 200 and len((await r.json())["v"]) == 12
        assert (await c.get("/api/push/key")).status == 401
        r = await c.post("/api/push/peer", data=b"[]", headers={"X-Peer-Sig": "falsa"})
        assert r.status == 403
        # login
        r = await c.post("/api/login", json={"pin": "0000"})
        assert r.status == 403
        r = await c.post("/api/login", data="no es json")
        assert r.status == 403
        r = await c.post("/api/login", json={"pin": "4321"})
        assert r.status == 200
        s = await (await c.get("/api/sesion")).json()
        assert s == {"pin": True, "pin_len": 4, "clave": False, "ok": True}, s
        # lista blanca
        bad = [
            {"domain": "switch", "service": "turn_on", "entity_id": "switch.robot_cortacesped,switch.garaje"},
            {"domain": "switch", "service": "turn_on", "entity_id": "switch.garaje"},
            {"domain": "switch", "service": "turn_on", "entity_id": ["switch.robot_cortacesped_eco"]},
            {"domain": "switch", "service": "turn_on", "entity_id": "button.robot_cortacesped_cortar_1_hora"},
            {"domain": "light", "service": "turn_on", "entity_id": "light.robot_cortacesped"},
            {"domain": "switch", "service": "turn_on", "entity_id": "switch.robot_cortacesped_eco x"},
        ]
        for b in bad:
            r = await c.post("/api/servicio", json=b)
            assert r.status == 403, (b, r.status)
        r = await c.post("/api/servicio", data="[1,2]", headers={"Content-Type": "application/json"})
        assert r.status == 403
        # otra página web no puede dar órdenes con la sesión del móvil: ni con la cabecera del navegador ni, sin ella,
        # con un tipo de contenido que no sea JSON (un formulario o un fetch no-cors no puede mandar application/json)
        orden = {"domain": "switch", "service": "turn_on", "entity_id": "switch.robot_cortacesped_eco"}
        for h in ({"Sec-Fetch-Site": "cross-site"}, {"Sec-Fetch-Site": "same-site"}):
            r = await c.post("/api/servicio", json=orden, headers=h)
            assert r.status == 403 and (await r.json())["error"] == "origen no permitido", (h, r.status)
        r = await c.post("/api/servicio", data=json.dumps(orden), headers={"Content-Type": "text/plain"})
        assert r.status == 403 and (await r.json())["error"] == "origen no permitido"
        r = await c.post("/api/servicio", json=orden, headers={"Sec-Fetch-Site": "same-origin"})
        assert r.status == 502  # la propia app: llega a HA (que aquí no existe)
        assert (await c.post("/api/logout")).status == 200  # sin cuerpo ni tipo, como lo manda la app
        assert (await c.post("/api/login", json={"pin": "4321"})).status == 200
        # orden válida: pasa el filtro y falla al llegar a HA (no hay HA en el puerto 9) con 502 en JSON
        r = await c.post("/api/servicio", json={"domain": "switch", "service": "turn_on", "entity_id": "switch.robot_cortacesped_eco"})
        assert r.status == 502 and "error" in await r.json(), r.status
        for path, body in (("/api/durante", {"accion": "cortar", "horas": 1}), ("/api/programacion", {"tasks": []})):
            r = await c.post(path, json=body)
            assert r.status == 502 and "error" in await r.json(), (path, r.status)
        r = await c.get("/api/historial")
        assert r.status == 502
        # con sesión: sin pywebpush no hay clave (503); con él, py_vapid la crea y la suscripción sin https se rechaza
        r = await c.get("/api/push/key")
        assert r.status == 200 and "key" in await r.json()
        bad = {"subscription": {"endpoint": "http://no-https", "keys": {"p256dh": "a", "auth": "b"}}}
        assert (await c.post("/api/push/subscribe", json=bad)).status in (400, 503)
        cookie = c.session.cookie_jar.filter_cookies(c.make_url("/")).get(server.COOKIE).value
    # un PIN nuevo invalida las sesiones viejas
    os.environ["APP_PIN"] = "9999"
    async with TestClient(TestServer(server.make_app())) as c2:
        c2.session.cookie_jar.update_cookies({server.COOKIE: cookie})
        assert not (await (await c2.get("/api/sesion")).json())["ok"]
    # límite global: 20 fallos desde IPs distintas bloquean a todos
    os.environ["APP_PIN"] = "4321"
    async with TestClient(TestServer(server.make_app())) as c3:
        codes = [(await c3.post("/api/login", json={"pin": "0"}, headers={"CF-Connecting-IP": f"10.0.0.{i}"})).status for i in range(21)]
        assert codes[:20] == [403] * 20 and codes[20] == 429, codes
        r = await c3.post("/api/login", json={"pin": "4321"}, headers={"CF-Connecting-IP": "10.9.9.9"})
        assert r.status == 429
        h = (await c3.get("/")).headers
        assert h.get("Strict-Transport-Security", "").startswith("max-age="), "falta HSTS"
        assert (await c3.get("/api/sesion")).headers.get("Cache-Control") == "no-store", "la API no debe cachearse"
        r = await c3.get("/x?a=1", headers={"CF-Connecting-IP": "1.2.3.4", "X-Forwarded-Proto": "http"}, allow_redirects=False)
        assert r.status == 308 and r.headers["Location"].startswith("https://") and r.headers["Location"].endswith("/x?a=1")
    # PIN largo: los fallos de un extraño no dejan fuera a los demás; él sí queda fuera
    os.environ["APP_PIN"] = "12345678"
    async with TestClient(TestServer(server.make_app())) as c4:
        codes = [(await c4.post("/api/login", json={"pin": "0"}, headers={"CF-Connecting-IP": f"10.0.1.{i}"})).status for i in range(25)]
        assert codes == [403] * 25, codes
        codes = [(await c4.post("/api/login", json={"pin": "0"}, headers={"CF-Connecting-IP": "9.9.9.9"})).status for i in range(6)]
        assert codes[:5] == [403] * 5 and codes[5] == 429, codes
        r = await c4.post("/api/login", json={"pin": "12345678"}, headers={"CF-Connecting-IP": "8.8.8.8"})
        assert r.status == 200
        exp = int(r.cookies[server.COOKIE].value.split(".")[0]) - __import__("time").time()
        assert 25 * 86400 < exp <= 30 * 86400, exp
    # contraseña aparte del PIN: entra con cualquiera de los dos; la de menos de 8 no se usa
    os.environ["APP_PASS"] = "Cesped-Verde"
    async with TestClient(TestServer(server.make_app())) as c5:
        assert (await (await c5.get("/api/sesion")).json())["clave"] is True
        assert (await c5.post("/api/login", json={"clave": "cesped-verde"})).status == 403
        assert (await c5.post("/api/login", json={"clave": "Cesped-Verde"})).status == 200
        assert (await (await c5.get("/api/sesion")).json())["ok"]
        cookie5 = c5.session.cookie_jar.filter_cookies(c5.make_url("/")).get(server.COOKIE).value
    os.environ["APP_PASS"] = "corta"
    async with TestClient(TestServer(server.make_app())) as c6:
        s = await (await c6.get("/api/sesion")).json()
        assert s["clave"] is False and not s["ok"]
        c6.session.cookie_jar.update_cookies({server.COOKIE: cookie5})
        assert not (await (await c6.get("/api/sesion")).json())["ok"], "cambiar la contraseña cierra las sesiones"
        assert (await c6.post("/api/login", json={"clave": "corta"})).status == 403
    # huella en vez de contraseña a la vista: manda sobre APP_PASS, cambiarla cierra las sesiones y mal escrita no abre
    os.environ["APP_PASS"] = "Cesped-Verde"
    os.environ["APP_PASS_HASH"] = server.hash_clave("Hierba-Alta")
    async with TestClient(TestServer(server.make_app())) as c7:
        c7.session.cookie_jar.update_cookies({server.COOKIE: cookie5})
        s = await (await c7.get("/api/sesion")).json()
        assert s["clave"] is True and not s["ok"], s
        for mala in ("Cesped-Verde", "", None, 5, "x" * 5000, "\ud800"):
            r = await c7.post("/api/login", json={"clave": mala}, headers={"CF-Connecting-IP": "10.0.2.1" if mala else "10.0.2.2"})
            assert r.status == 403, (mala, r.status)
        assert (await c7.post("/api/login", json={"clave": "Hierba-Alta"})).status == 200
        assert (await (await c7.get("/api/sesion")).json())["ok"]
        # muchos a la vez desde el mismo sitio: solo se prueban 5 (y como mucho uno más, el que iba en paralelo)
        rs = await asyncio.gather(*(c7.post("/api/login", json={"clave": "nada-de-nada"}, headers={"CF-Connecting-IP": "10.0.3.1"}) for _ in range(20)))
        assert 5 <= [r.status for r in rs].count(403) <= 6, [r.status for r in rs]
    del os.environ["APP_PIN"]
    for rota in ("scrypt$mal", "md5$AAAAAAAAAAAAAAAAAAAAAA==$AAAA", "Hierba-Alta", "scrypt$$"):
        os.environ["APP_PASS_HASH"] = rota
        async with TestClient(TestServer(server.make_app())) as c8:
            s = await (await c8.get("/api/sesion")).json()
            assert s["pin"] and not s["ok"] and not s["clave"], (rota, s)
            assert (await c8.post("/api/login", json={"clave": "Cesped-Verde"})).status == 403
            assert (await c8.get("/api/historial")).status == 401, "huella mal escrita: cerrada, no abierta"
    del os.environ["APP_PASS"], os.environ["APP_PASS_HASH"]
    os.environ["APP_PIN"] = "4321"
    # varios robots: el McCulloch siempre primero; las entradas mal escritas de ROBOTS se ignoran
    os.environ["ROBOTS"] = "landroid:Landroid:landroid, Mal:Nombre:landroid,x:y:otro,robot_cortacesped:Repe:mcculloch"
    async with TestClient(TestServer(server.make_app())) as c4:
        await c4.post("/api/login", json={"pin": "4321"})
        robots = await (await c4.get("/api/robots")).json()
        assert [r["id"] for r in robots] == ["robot_cortacesped", "landroid"], robots
        assert robots[1] == {"id": "landroid", "name": "Landroid", "kind": "landroid", "locked": False, "open": True}
        ok = {"domain": "lawn_mower", "service": "dock", "entity_id": "lawn_mower.landroid"}
        assert (await c4.post("/api/servicio", json=ok)).status == 502  # pasa el filtro; no hay HA
        for e in ("lawn_mower.landroidx", "lawn_mower.landroid,lawn_mower.vecino", "switch.mal_eco"):
            r = await c4.post("/api/servicio", json={**ok, "entity_id": e})
            assert r.status == 403, e
        assert (await c4.get("/api/historial?r=landroid&e=actividad")).status == 502
        # nombre: se guarda y lo ven todos
        assert (await c4.post("/api/robots/nombre", json={"id": "landroid", "name": "  Robot   de abajo "})).status == 200
        assert (await c4.post("/api/robots/nombre", json={"id": "otro", "name": "x"})).status == 400
        # Landroid: su horario no se graba desde aquí (la nube tarda y se pisa), corte puntual de 10 min a 2 h, ajustes con valor válido
        una = [{"start": "09:00", "end": "10:00", "days": ["monday"]}]
        assert (await c4.post("/api/programacion", json={"r": "landroid", "tasks": una})).status == 400
        assert (await c4.post("/api/programacion", json={"r": "nadie", "tasks": []})).status == 400
        # …pero sí una franja cada vez
        fr = {"r": "landroid", "op": "add", "day": "monday", "start": "09:00", "duration": 60, "boundary": True}
        assert (await c4.post("/api/franja", json=fr)).status == 502  # válida; aquí no hay HA
        assert (await c4.post("/api/franja", json={**fr, "r": "robot_cortacesped"})).status == 400
        assert (await c4.post("/api/franja", json={**fr, "day": "lunes"})).status == 400
        assert (await c4.post("/api/franja", json={**fr, "start": "9:00"})).status == 400
        assert (await c4.post("/api/franja", json={**fr, "start": "23:30", "duration": 60})).status == 400  # pasa de medianoche
        assert (await c4.post("/api/franja", json={**fr, "op": "edit"})).status == 400  # sin la franja a cambiar
        assert (await c4.post("/api/franja", json={**fr, "op": "edit", "current_day": "monday", "current_start": "08:00"})).status == 502
        assert (await c4.post("/api/franja", json={"r": "landroid", "op": "delete", "day": "friday", "start": "09:00"})).status == 502
        assert (await c4.post("/api/durante", json={"r": "landroid", "accion": "cortar", "horas": 5})).status == 400
        assert (await c4.post("/api/durante", json={"r": "landroid", "accion": "cortar", "horas": 1})).status == 502
        num = {"domain": "number", "service": "set_value", "entity_id": "number.landroid_par_motor"}
        assert (await c4.post("/api/servicio", json={**num, "value": "x"})).status == 400
        assert (await c4.post("/api/servicio", json={**num, "value": 5})).status == 502
        assert (await c4.post("/api/servicio", json={**num, "entity_id": "number.otra_cosa", "value": 5})).status == 403
        # contraseña del Landroid: quien la pone sigue dentro en su móvil
        assert (await c4.post("/api/robots/clave", json={"id": "landroid", "nueva": "12"})).status == 400
        assert (await c4.post("/api/robots/clave", json={"id": "landroid", "nueva": "2468"})).status == 200
        assert (await c4.post("/api/servicio", json=ok)).status == 502
    # otro móvil con el PIN de la app pero sin la contraseña del Landroid: ni lo ve ni lo toca
    async with TestClient(TestServer(server.make_app())) as c5:
        await c5.post("/api/login", json={"pin": "4321"})
        robots = {r["id"]: r for r in await (await c5.get("/api/robots")).json()}
        assert robots["landroid"]["name"] == "Robot de abajo" and robots["landroid"]["locked"] and not robots["landroid"]["open"]
        assert robots["robot_cortacesped"]["open"]
        assert (await c5.post("/api/servicio", json=ok)).status == 423
        assert (await c5.get("/api/historial?r=landroid")).status == 423
        assert (await c5.post("/api/robots/nombre", json={"id": "landroid", "name": "Mío"})).status == 423
        assert (await c5.post("/api/robots/clave", json={"id": "landroid", "nueva": ""})).status == 403  # quitarla pide la actual
        assert (await c5.post("/api/robots/abrir", json={"id": "landroid", "pin": "0000"})).status == 403
        assert (await c5.post("/api/robots/abrir", json={"id": "landroid", "pin": "2468"})).status == 200
        assert (await c5.post("/api/servicio", json=ok)).status == 502
        assert (await c5.post("/api/robots/cerrar", json={"id": "landroid"})).status == 200
        assert (await c5.post("/api/servicio", json=ok)).status == 423
        # cerrar sesión también vuelve a cerrar los robots que se desbloquearon en ese móvil
        assert (await c5.post("/api/robots/abrir", json={"id": "landroid", "pin": "2468"})).status == 200
        await c5.post("/api/logout")
        await c5.post("/api/login", json={"pin": "4321"})
        assert (await c5.post("/api/servicio", json=ok)).status == 423
        # la copia entre Pis va firmada
        assert (await c5.post("/api/robots/peer", data=b"{}", headers={"X-Peer-Sig": "falsa"})).status == 403
        # quitarla con la actual
        assert (await c5.post("/api/robots/clave", json={"id": "landroid", "actual": "2468", "nueva": ""})).status == 200
        assert (await c5.post("/api/servicio", json=ok)).status == 502
        # copia entre Pis: una vieja (reenviada) no pisa nada y devuelve la buena; una más nueva sí entra
        import hashlib, hmac, json as _json  # noqa: E401
        secret = bytes.fromhex((server.HERE / ".app_secret").read_text().strip())
        sig = lambda b: hmac.new(secret, b"robots-peer:" + b, hashlib.sha256).hexdigest()  # noqa: E731
        old = _json.dumps({"v": 1, "robots": {"landroid": {"name": "Viejo"}}}).encode()
        r = await c5.post("/api/robots/peer", data=old, headers={"X-Peer-Sig": sig(old)})
        back = await r.read()
        assert r.status == 200 and _json.loads(back)["robots"]["landroid"]["name"] == "Robot de abajo"
        assert r.headers["X-Peer-Sig"] == sig(back)  # la respuesta va firmada
        new = _json.dumps({"v": 9e12, "robots": {"landroid": {"name": "Nuevo"}}}).encode()
        assert (await c5.post("/api/robots/peer", data=new, headers={"X-Peer-Sig": sig(new)})).status == 200
        names = {x["id"]: x["name"] for x in await (await c5.get("/api/robots")).json()}
        assert names["landroid"] == "Nuevo", names
        # avisos: solo servicios push de verdad (nada de mandar peticiones a otras direcciones)
        evil = {"subscription": {"endpoint": "https://10.0.0.1/x", "keys": {"p256dh": "a", "auth": "b"}}}
        assert (await c5.post("/api/push/subscribe", json=evil)).status in (400, 503)
    # archivo de nombres/contraseñas cortado (apagón a medias): todo cerrado, no todo abierto, hasta la copia buena
    (server.HERE / "robots_cfg.json").write_text('{"v": 1, "robo')
    async with TestClient(TestServer(server.make_app())) as c6:
        await c6.post("/api/login", json={"pin": "4321"})
        assert (await c6.post("/api/servicio", json=ok)).status == 423
        good = _json.dumps({"v": 9e12 + 1, "robots": {}}).encode()
        assert (await c6.post("/api/robots/peer", data=good, headers={"X-Peer-Sig": sig(good)})).status == 200
        assert (await c6.post("/api/servicio", json=ok)).status == 502
        # suscripciones entre Pis: solo entra una copia más nueva; la misma reenviada o el formato viejo, no
        psig = lambda b: hmac.new(secret, b"push-peer:" + b, hashlib.sha256).hexdigest()  # noqa: E731
        newer = _json.dumps({"v": 9e12, "subs": []}).encode()
        r1 = await c6.post("/api/push/peer", data=newer, headers={"X-Peer-Sig": psig(newer)})
        if r1.status != 404:  # sin pywebpush no hay avisos
            assert r1.status == 200
            stale = await c6.post("/api/push/peer", data=newer, headers={"X-Peer-Sig": psig(newer)})
            assert stale.status == 409
            # y la contesta con su lista firmada, para que la otra Pi (recién arrancada) se ponga al día
            raw = await stale.read()
            assert stale.headers["X-Peer-Sig"] == psig(raw) and _json.loads(raw)["v"] == 9e12 and _json.loads(raw)["subs"] == []
            assert (await c6.post("/api/push/peer", data=b"[]", headers={"X-Peer-Sig": psig(b"[]")})).status == 400
    del os.environ["ROBOTS"]
    print("servidor: todo OK")


asyncio.run(main())
