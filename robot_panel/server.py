"""Panel «Mi robot» para una Raspberry: sirve la app y habla con Home Assistant por su API REST.

Solo deja leer las entidades del robot y llamar a las órdenes del robot (lista cerrada), así
que el token de HA nunca llega al navegador.

Variables (fichero robot_app.env junto a este script):
  HA_URL        http://homeassistant.local:8123
  HA_TOKEN      token de larga duración de HA (Perfil > Seguridad); lo pone el usuario
  APP_PIN       PIN para abrir la app (vacio = sin bloqueo); lo pone el usuario con set_pin.sh
  APP_PASS_HASH huella de la contraseña para entrar (aparte del PIN); la saca «python3 server.py --hash»
  PORT          8106
  ROBOT_PREFIX  prefijo de las entidades del robot (por defecto robot_cortacesped)
  ROBOT_NAME    nombre que se ve en la app (por defecto McCulloch)
  ROBOTS        más robots, p. ej. landroid:Landroid:landroid (prefijo:nombre:tipo, separados por comas)
  PROXY_PREFIX  prefijo de los sensores del receptor Bluetooth (ESP32) del McCulloch, solo lectura;
                vacío = la app no lo enseña

Como complemento de HA (ingress) no hace falta nada: el supervisor da la URL y el token.
"""

from __future__ import annotations

import asyncio
import base64
import binascii
import hashlib
import hmac
import json
import logging
import math
import os
import re
import secrets
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

from aiohttp import ClientError, ClientSession, ClientTimeout, web

HERE = Path(__file__).resolve().parent
LOG = logging.getLogger("panel")


def parse_robots() -> list[dict]:
    """El primero es el McCulloch (ROBOT_PREFIX); ROBOTS=prefijo:Nombre:tipo,... añade más (tipo mcculloch | landroid)."""
    prefix = os.environ.get("ROBOT_PREFIX", "").strip() or "robot_cortacesped"
    out = [{"id": prefix, "name": os.environ.get("ROBOT_NAME", "").strip()[:40] or "McCulloch", "kind": "mcculloch"}]
    for item in os.environ.get("ROBOTS", "").split(","):
        parts = [p.strip() for p in item.split(":")]
        if (len(parts) == 3 and re.fullmatch(r"[a-z0-9_]+", parts[0]) and parts[2] in ("mcculloch", "landroid")
                and parts[0] not in [r["id"] for r in out]):
            out.append({"id": parts[0], "name": parts[1][:40] or parts[0], "kind": parts[2]})
    return out


def proxy_states(data: list[dict], proxy: str) -> list[dict]:
    """Sensores del receptor Bluetooth (señal, tiempo encendido...): solo sensor/binary_sensor, nunca algo que mande órdenes."""
    if not proxy:
        return []
    return [s for s in data if s["entity_id"].split(".", 1)[0] in ("sensor", "binary_sensor")
            and s["entity_id"].split(".", 1)[1].startswith(proxy + "_")]


# lo único que la app usa de cada entidad. HA manda más (quién dio la última orden, la posición o el número de serie si
# la integración los pone) y no tiene por qué salir hacia los móviles
ATTRS = {"friendly_name", "unit_of_measurement", "options", "min", "max", "step", "installed_version",
         "pide_emparejar", "se_oye", "receptor_olvida", "tareas", "cambio", "slots", "schedule_entries", "inicio", "duracion_s", "avisos", "total",
         "incidentes", "medido", "receptor", "peor_24h", "mejor_24h", "muestras_24h"}


def slim(s: dict) -> dict:
    return {**{k: s[k] for k in ("entity_id", "state", "last_changed", "last_updated") if k in s},
            "attributes": {k: v for k, v in (s.get("attributes") or {}).items() if k in ATTRS}}


def entity_re(ids: list[str]) -> re.Pattern:
    # una sola entidad de alguno de los robots, nunca una lista separada por comas (HA la trocearía)
    return re.compile(rf"(lawn_mower|button|switch|number|select)\.({'|'.join(map(re.escape, ids))})(_[a-z0-9_]+)?")
ALLOWED = {
    ("lawn_mower", "start_mowing"), ("lawn_mower", "pause"), ("lawn_mower", "dock"),
    ("button", "press"), ("switch", "turn_on"), ("switch", "turn_off"),
    ("number", "set_value"), ("select", "select_option"),  # ajustes con valor (retraso por lluvia, zona…)
}
WEEK = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def cut_offline(act: list[dict], live: list[dict]) -> list[dict]:
    """Historial de actividad con «unavailable» mientras el cortacésped no está conectado.

    `act` (sensor de actividad, guarda su último valor sin conexión) y `live` (lawn_mower, que sí se cae) son
    listas {t, v} ordenadas; sale una sola lista {t, v} donde cada tramo sin conexión vale «unavailable»."""
    off = ("unavailable", "unknown")
    ev = sorted([(p["t"], 0, p["v"]) for p in act] + [(p["t"], 1, p["v"]) for p in live],
                key=lambda e: (datetime.fromisoformat(e[0]), e[1]))
    out, cur, online = [], None, not live  # sin historial del cortacésped no se recorta nada
    for t, src, v in ev:
        if src:
            online = v not in off
        else:
            cur = v
        val = cur if online else "unavailable"
        if val is not None and (not out or out[-1]["v"] != val):
            out.append({"t": t, "v": val})
    return out


def load_env() -> None:
    env = HERE / "robot_app.env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip("\"'"))


# El panel no carga nada de fuera: todo «solo de este sitio». frame-ancestors 'self' deja que HA lo
# muestre en su barra lateral (el ingress es el mismo origen) pero no que otra web lo meta en un iframe.
def csp(html: str = "") -> str:
    """Solo se ejecutan los scripts que trae la propia página, por su huella: uno colado en un texto no arranca."""
    hashes = "".join(f" 'sha256-{base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()}'"
                     for s in re.findall(r"<script>(.*?)</script>", html, re.S))
    return (f"default-src 'self'; script-src 'self'{hashes}; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
            "connect-src 'self'; object-src 'none'; frame-ancestors 'self'; base-uri 'none'; form-action 'self'")


SECURITY_HEADERS = {
    "X-Robots-Tag": "noindex, nofollow",  # es la app de una casa: fuera de los buscadores
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=()",
    # el navegador que ya entró una vez por https no vuelve a probar http (ni deja que se lo cuelen)
    "Strict-Transport-Security": "max-age=31536000",
}

COOKIE = "rob_sesion"
SESSION_DAYS = 30  # pasado un mes se vuelve a pedir el PIN: un móvil perdido no queda dentro medio año
MAX_FAILS, FAIL_WINDOW = 5, 300  # 5 PIN fallidos en 5 min bloquean esa IP 5 min
DAY_MAX_FAILS = 30  # y 30 en un día dejan a esa IP fuera hasta el día siguiente
# Límite para todos a la vez (por si alguien falsea la IP desde dentro de casa). Con un PIN corto tiene que ser
# bajo, aunque así un extraño pueda dejar a la familia sin entrar una hora; con 6 cifras o más ya no hace falta.
GLOBAL_WINDOW = 3600
def global_max_fails(pin: str) -> int:
    return 20 if len(pin) < 6 else 500


def _scrypt(clave: str, salt: bytes) -> bytes:
    return hashlib.scrypt(clave.encode(errors="replace"), salt=salt, n=2**14, r=8, p=1, dklen=32)


def hash_clave(clave: str) -> str:
    """Huella de la contraseña (scrypt$sal$huella): con ella se comprueba, pero no se puede leer la contraseña."""
    salt = secrets.token_bytes(16)
    return "$".join(("scrypt", base64.b64encode(salt).decode(), base64.b64encode(_scrypt(clave, salt)).decode()))


def leer_hash(txt: str) -> tuple[bytes, bytes] | None:
    """(sal, huella), o None si está mal escrita."""
    try:
        tipo, salt, dk = txt.split("$")
        out = base64.b64decode(salt, validate=True), base64.b64decode(dk, validate=True)
    except (ValueError, binascii.Error):
        return None
    return out if tipo == "scrypt" and len(out[0]) >= 8 and len(out[1]) == 32 else None


def write_atomic(path: Path, data: bytes) -> None:
    """Escribe entero o nada: un apagón a medias no deja el archivo vacío ni cortado."""
    path = Path(os.path.realpath(path))  # en Docker es un enlace a /data: cambiarlo por un fichero lo perdía al reiniciar
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    tmp.chmod(0o600)
    os.replace(tmp, path)


def load_secret() -> bytes:
    """Clave para firmar la cookie de sesion; se crea una vez y se guarda junto al script."""
    f = HERE / ".app_secret"
    try:
        key = bytes.fromhex(f.read_text().strip())
    except (OSError, ValueError):
        key = b""
    if len(key) != 32:  # falta, vacía o cortada: una clave vacía dejaría falsificar sesiones
        key = secrets.token_bytes(32)
        write_atomic(f, key.hex().encode())
    return key


def make_app() -> web.Application:
    supervisor = os.environ.get("SUPERVISOR_TOKEN", "")
    ha = os.environ.get("HA_URL", "http://supervisor/core" if supervisor else "http://homeassistant.local:8123").rstrip("/")
    pin = os.environ.get("APP_PIN", "")
    # contraseña aparte del PIN (letras, 8 o más): otra forma de entrar, p. ej. desde el ordenador
    # mejor su huella (APP_PASS_HASH) que la contraseña a la vista en el fichero y en las copias; si está, manda ella
    app_pass, pass_hash = os.environ.get("APP_PASS", ""), os.environ.get("APP_PASS_HASH", "")
    con_llave = bool(pin or app_pass or pass_hash)  # una contraseña mal puesta deja la app cerrada, nunca abierta
    huella = leer_hash(pass_hash) if pass_hash else None
    if pass_hash:
        app_pass = ""
        if not huella:
            LOG.error("APP_PASS_HASH está mal escrito: no se puede entrar con contraseña")
    elif app_pass and len(app_pass) < 8:
        LOG.error("APP_PASS tiene menos de 8 caracteres: no se usa")
        app_pass = ""
    calculando = asyncio.Semaphore(2)  # cada comprobación gasta 16 MB: como mucho dos a la vez
    secret = load_secret()
    robots = parse_robots()
    ids = [r["id"] for r in robots]
    kinds = {r["id"]: r["kind"] for r in robots}
    ENTITY_RE = entity_re(ids)
    PREFIX = ids[0]
    proxy = os.environ.get("PROXY_PREFIX", "").strip()
    proxy = proxy if re.fullmatch(r"[a-z0-9_]+", proxy) and proxy not in ids else ""
    fails: dict[str, list[float]] = {}
    all_fails: list[float] = []
    # la firma incluye el PIN: al cambiarlo, todas las sesiones anteriores dejan de valer
    pin_tag = hashlib.sha256(f"{pin}\0{pass_hash or app_pass}".encode()).hexdigest()[:16]  # y al cambiar la contraseña

    def sign(exp: int) -> str:
        return hmac.new(secret, f"{exp}.{pin_tag}".encode(), hashlib.sha256).hexdigest()

    def session_ok(req) -> bool:
        if not con_llave:
            return True
        try:
            exp, sig = req.cookies.get(COOKIE, "").split(".")
            return int(exp) > time.time() and hmac.compare_digest(sig.encode(), sign(int(exp)).encode())
        except ValueError:
            return False

    @web.middleware
    async def auth(req, handler):
        # órdenes que vienen de OTRA página web (un formulario o un fetch «no-cors» desde cualquier equipo de la red
        # que tenga abierta una web ajena): sin PIN las daría por buenas. Las copias firmadas entre Pis no pasan por aquí
        if req.method == "POST" and req.path.startswith("/api/") and req.path not in ("/api/push/peer", "/api/robots/peer"):
            site = req.headers.get("Sec-Fetch-Site")  # lo pone el navegador y la página no lo puede cambiar
            if site is not None:
                cross = site not in ("same-origin", "none")
            else:  # navegador antiguo: otra web no puede mandar application/json sin pedir permiso antes (y aquí no se da)
                cross = req.path != "/api/logout" and req.content_type != "application/json"
            if cross:
                return web.json_response({"error": "origen no permitido"}, status=403)
        # sin sesión: login, estado de la sesión, salud, versión (para recargar la app) y las copias firmadas entre Pis
        if (req.path.startswith("/api/") and not session_ok(req)
                and req.path not in ("/api/login", "/api/sesion", "/api/salud", "/api/version", "/api/push/peer",
                                     "/api/robots/peer")):
            return web.json_response({"error": "pin"}, status=401)
        return await handler(req)

    async def sesion(req):
        return web.json_response({"pin": con_llave, "pin_len": len(pin), "clave": bool(app_pass or huella), "ok": session_ok(req)})

    def client_ip(req) -> str:
        return req.headers.get("CF-Connecting-IP") or req.remote or "?"

    def too_many(ip: str) -> bool:
        # CF-Connecting-IP se puede falsear si alguien llega directo al puerto: por eso hay
        # además un límite global que no depende de la IP (frena probar los 10 000 PIN).
        now = time.time()
        for k in [k for k, v in fails.items() if not v or now - v[-1] > 86400]:
            del fails[k]
        all_fails[:] = [t for t in all_fails if now - t < GLOBAL_WINDOW]
        mine = fails.get(ip, [])
        recent = [t for t in mine if now - t < FAIL_WINDOW]
        return len(recent) >= MAX_FAILS or len(mine) >= DAY_MAX_FAILS or len(all_fails) >= global_max_fails(pin)

    def failed(ip: str) -> None:
        now = time.time()
        fails[ip] = [t for t in fails.get(ip, []) if now - t < 86400] + [now]
        all_fails.append(now)

    def secure_cookie(req) -> bool:
        return req.headers.get("X-Forwarded-Proto") == "https" or req.secure

    async def entra(ip: str, body: dict) -> bool | None:
        """True = pasa, False = no, None = demasiados intentos. El límite se mira aquí, con la petición ya leída y el
        turno cogido: mirándolo antes, muchos intentos a la vez pasaban todos sin contar."""
        if too_many(ip):
            return None
        dado = str(body.get("clave") or "")
        ok = bool(pin) and hmac.compare_digest(str(body.get("pin", "")).encode(errors="replace"), pin.encode())
        ok = ok or bool(app_pass) and hmac.compare_digest(dado.encode(errors="replace"), app_pass.encode())
        if not ok and huella and 0 < len(dado) <= 256:
            ok = hmac.compare_digest(await asyncio.to_thread(_scrypt, dado, huella[0]), huella[1])
        if not ok:
            failed(ip)
        return ok

    async def login(req):
        ip = client_ip(req)
        body = await body_of(req)  # un cuerpo que no es un objeto (p. ej. «[]») no tumba la petición
        async with calculando:
            ok = await entra(ip, body)
        if ok is None:
            return web.json_response({"error": "Demasiados intentos. Espera unos minutos."}, status=429)
        if not ok:
            return web.json_response({"error": "PIN incorrecto"}, status=403)
        fails.pop(ip, None)
        exp = int(time.time()) + SESSION_DAYS * 86400
        resp = web.json_response({"ok": True})
        resp.set_cookie(COOKIE, f"{exp}.{sign(exp)}", max_age=SESSION_DAYS * 86400, httponly=True, samesite="Strict",
                        secure=secure_cookie(req))
        return resp

    # ---------- robots: nombre que se ve y contraseña propia (p. ej. para que otro de la casa no lo toque) ----------
    # robots_cfg.json: {"v": marca de tiempo, "robots": {id: {"name": str, "pin": hash pbkdf2}}}. Se copia a la otra
    # Pi: gana siempre la versión más nueva (una copia vieja reenviada no pisa nada), se reintenta si la otra no
    # contesta y al arrancar se sincronizan las dos (la que estaba apagada recoge los cambios).
    cfg_file = HERE / "robots_cfg.json"
    cfg: dict = {}
    cfg_v = [0.0]
    # archivo de nombres/contraseñas ilegible: todos los robots cerrados hasta que llegue la copia de la otra Pi
    # (antes se quedaban todos ABIERTOS, sin contraseña)
    broken = [False]

    def adopt(data) -> None:
        raw = data.get("robots", data) if isinstance(data, dict) else {}  # formato antiguo: sin "v"
        cfg.clear()
        cfg.update({k: v for k, v in raw.items() if k in ids and isinstance(v, dict)})
        cfg_v[0] = float(data.get("v", 0)) if isinstance(data, dict) and "robots" in data else 0.0
        # formato antiguo: con 0 empataba con la otra Pi vacía y no se copiaba nunca (allí, robot sin su contraseña)
        cfg_v[0] = cfg_v[0] or float(bool(cfg))
        broken[0] = False

    try:
        adopt(json.loads(cfg_file.read_text(encoding="utf-8")))
    except FileNotFoundError:
        pass
    except (OSError, ValueError):
        LOG.error("robots_cfg.json ilegible: robots cerrados hasta recibir la copia de la otra Pi")
        broken[0] = True
    peer = os.environ.get("PEER_URL", "").rstrip("/")

    def cfg_blob() -> bytes:
        return json.dumps({"v": cfg_v[0], "robots": cfg}, ensure_ascii=False).encode()

    def save_cfg(bump: bool = True) -> None:
        if bump:
            cfg_v[0] = max(time.time(), cfg_v[0] + 0.001)
        write_atomic(cfg_file, cfg_blob())

    def peer_sig(body: bytes) -> str:
        return hmac.new(secret, b"robots-peer:" + body, hashlib.sha256).hexdigest()

    def sig_ok(got: str, body: bytes) -> bool:
        return hmac.compare_digest(got.encode(errors="replace"), peer_sig(body).encode())

    async def replicate_cfg(tries: int = 10) -> None:
        """Manda la configuración a la otra Pi; si la de allí es más nueva, se queda con la suya."""
        if not peer:
            return
        for n in range(tries):
            body = cfg_blob()
            try:
                async with ClientSession(timeout=ClientTimeout(total=5)) as s, \
                        s.post(f"{peer}/api/robots/peer", data=body, headers={"X-Peer-Sig": peer_sig(body)}) as r:
                    reply = await r.read()
                    if r.status == 200:
                        theirs = json.loads(reply or b"{}")
                        if theirs.get("robots") is not None and sig_ok(r.headers.get("X-Peer-Sig", ""), reply) \
                                and float(theirs.get("v", 0)) > cfg_v[0]:
                            adopt(theirs)
                            save_cfg(bump=False)
                        return
                    LOG.warning("La otra Pi no aceptó la configuración de robots: %s", r.status)
            except (ClientError, TimeoutError, ValueError) as e:
                LOG.warning("No llego a la otra Pi para copiar la configuración de robots (%s/%s): %s", n + 1, tries, e)
            await asyncio.sleep(min(60, 5 * 2 ** n))

    def replicate_soon() -> None:
        asyncio.get_running_loop().create_task(replicate_cfg())

    def rname(rid: str) -> str:
        return (cfg.get(rid) or {}).get("name") or next(r["name"] for r in robots if r["id"] == rid)

    def lock_of(rid: str) -> str | None:
        if broken[0]:
            return "!"  # ningún PIN da este hash: cerrado hasta tener la configuración buena
        return (cfg.get(rid) or {}).get("pin")

    def pin_hash(p: str) -> str:
        return hashlib.pbkdf2_hmac("sha256", p.encode(), secret, 120_000).hex()

    def ul_cookie(rid: str) -> str:
        return f"rob_ul_{rid}"

    def ul_sign(rid: str, exp: int) -> str:
        # ligada a la contraseña: si se cambia, los desbloqueos anteriores dejan de valer
        return hmac.new(secret, f"ul.{rid}.{exp}.{lock_of(rid)}".encode(), hashlib.sha256).hexdigest()

    def is_open(req, rid: str) -> bool:
        if not lock_of(rid):
            return True
        try:
            exp, sig = req.cookies.get(ul_cookie(rid), "").split(".")
            return int(exp) > time.time() and hmac.compare_digest(sig.encode(), ul_sign(rid, int(exp)).encode())
        except ValueError:
            return False

    def visible(req) -> list[str]:
        return [i for i in ids if is_open(req, i)]

    def robot_of(obj_id: str) -> str | None:
        """Robot al que pertenece un id de objeto (el prefijo más largo que encaje)."""
        for i in sorted(ids, key=len, reverse=True):
            if obj_id == i or obj_id.startswith(i + "_"):
                return i
        return None

    def set_open(resp, req, rid: str) -> None:
        exp = int(time.time()) + SESSION_DAYS * 86400
        resp.set_cookie(ul_cookie(rid), f"{exp}.{ul_sign(rid, exp)}", max_age=SESSION_DAYS * 86400, httponly=True,
                        samesite="Strict", secure=secure_cookie(req))

    def locked_resp():
        return web.json_response({"error": "Este robot tiene contraseña: desbloquéalo primero."}, status=423)

    async def lista(req):
        return web.json_response([{**r, "name": rname(r["id"]), "locked": bool(lock_of(r["id"])), "open": is_open(req, r["id"]),
                                   **({"proxy": proxy} if proxy and r["id"] == PREFIX else {})} for r in robots])

    async def nombre(req):
        body = await body_of(req)
        rid, name = body.get("id"), " ".join(str(body.get("name", "")).encode(errors="ignore").decode().split())[:30]
        if rid not in ids or not name:
            return web.json_response({"error": "nombre no válido"}, status=400)
        if not is_open(req, rid):
            return locked_resp()
        cfg.setdefault(rid, {})["name"] = name
        save_cfg()
        replicate_soon()
        return web.json_response({"ok": True, "name": name})

    # los fallos de la contraseña de un robot van en su propia cuenta (entrar con el PIN de la app borraba los suyos) y
    # se miran con la petición ya leída: antes, muchas a la vez pasaban todas sin contar
    async def clave(req):
        """Poner, cambiar o quitar la contraseña de un robot. Si ya tiene, hace falta la actual."""
        body, ip = await body_of(req), "robot:" + client_ip(req)
        if too_many(ip):
            return web.json_response({"error": "Demasiados intentos. Espera unos minutos."}, status=429)
        rid, actual, nueva = body.get("id"), str(body.get("actual", "")), str(body.get("nueva", ""))
        if rid not in ids or (nueva and not re.fullmatch(r"\d{4,8}", nueva)):
            return web.json_response({"error": "La contraseña tiene que ser de 4 a 8 cifras."}, status=400)
        if lock_of(rid) and not hmac.compare_digest(pin_hash(actual), lock_of(rid)):
            failed(ip)
            return web.json_response({"error": "La contraseña actual no es correcta."}, status=403)
        if nueva:
            cfg.setdefault(rid, {})["pin"] = pin_hash(nueva)
        else:
            cfg.setdefault(rid, {}).pop("pin", None)
        save_cfg()
        replicate_soon()
        if nueva:
            await req.app["push"]["forget_robot"](rid)  # sus avisos, solo a quien los vuelva a activar desbloqueado
        resp = web.json_response({"ok": True, "locked": bool(nueva)})
        if nueva:
            set_open(resp, req, rid)  # quien la pone sigue dentro en este móvil
        return resp

    async def abrir(req):
        body, ip = await body_of(req), "robot:" + client_ip(req)
        if too_many(ip):
            return web.json_response({"error": "Demasiados intentos. Espera unos minutos."}, status=429)
        rid = body.get("id")
        if rid not in ids:
            return web.json_response({"error": "robot no válido"}, status=400)
        if lock_of(rid) and not hmac.compare_digest(pin_hash(str(body.get("pin", ""))), lock_of(rid)):
            failed(ip)
            return web.json_response({"error": "Contraseña incorrecta"}, status=403)
        resp = web.json_response({"ok": True})
        if lock_of(rid):
            set_open(resp, req, rid)
        return resp

    async def cerrar(req):
        body = await body_of(req)
        resp = web.json_response({"ok": True})
        if body.get("id") in ids:
            resp.del_cookie(ul_cookie(body["id"]))
        return resp

    async def cfg_from_peer(req):
        body = await req.read()
        if not sig_ok(req.headers.get("X-Peer-Sig", ""), body):
            return web.json_response({"error": "firma"}, status=403)
        try:
            data = json.loads(body)
            theirs = float(data.get("v", 0))
        except (ValueError, TypeError, AttributeError):
            return web.json_response({"error": "datos"}, status=400)
        if "robots" in data and theirs > cfg_v[0]:
            adopt(data)
            save_cfg(bump=False)
            return web.json_response({"ok": True})
        # la mía es igual o más nueva: se la devuelvo (firmada) para que la otra Pi se ponga al día
        mine = cfg_blob()
        return web.Response(body=mine, content_type="application/json", headers={"X-Peer-Sig": peer_sig(mine)})

    async def logout(_):
        resp = web.json_response({"ok": True})
        resp.del_cookie(COOKIE)
        for rid in ids:  # también los robots desbloqueados en este móvil (antes seguían abiertos 180 días)
            resp.del_cookie(ul_cookie(rid))
        return resp
    token = os.environ.get("HA_TOKEN", "") or supervisor
    headers = {"Authorization": f"Bearer {token}"}

    async def al_dia() -> None:
        """Al arrancar y cada media hora, ponerse al día con la otra Pi (nombres y contraseñas): si estaba apagada más
        rato del que se insiste tras un cambio, no lo recibía nunca."""
        await replicate_cfg()
        while peer:
            await asyncio.sleep(1800)
            await replicate_cfg(1)

    async def on_startup(app):
        app["http"] = ClientSession(timeout=ClientTimeout(total=20), headers=headers)
        app["al_dia"] = asyncio.create_task(al_dia())

    async def on_cleanup(app):
        app["al_dia"].cancel()
        await app["http"].close()

    def no_token():
        return web.json_response({"error": "Falta HA_TOKEN en robot_app.env"}, status=503)

    async def index(req):
        # la página lleva dentro su versión: si una copia guardada sin red es vieja, al volver la red se recarga sola
        try:
            html = (HERE / "robot" / "index.html").read_text(encoding="utf-8").replace("__APP_VERSION__", version)
        except OSError:  # (devuelto, no lanzado: así también lleva las cabeceras de seguridad)
            return web.Response(status=404, text="No encontrado")
        # con huella: el móvil que ya la tiene recibe «no ha cambiado» en vez de la página entera cada vez que se abre
        headers = {"Cache-Control": "no-cache", "Content-Security-Policy": csp(html), "Vary": "Accept-Encoding"}
        tag = hashlib.sha256(html.encode()).hexdigest()[:20]
        if any(t.value == tag for t in req.if_none_match or ()):
            resp = web.Response(status=304, headers=headers)
        else:
            resp = web.Response(text=html, content_type="text/html", headers=headers)
        resp.etag = tag
        return resp

    # todos los estados de HA pesan mucho y cada móvil los pide cada 5 s: los que coinciden comparten la misma lectura
    lectura: dict = {"t": -1e9, "data": None}
    turno = asyncio.Lock()

    async def estado(req):
        if not token:
            return no_token()
        async with turno:
            if time.monotonic() - lectura["t"] > 2:
                try:
                    async with req.app["http"].get(f"{ha}/api/states") as r:
                        if r.status != 200:
                            return web.json_response({"error": f"HA respondió {r.status}"}, status=502)
                        lectura.update(data=await r.json(), t=time.monotonic())
                except (ClientError, TimeoutError) as e:
                    return unreachable(e)
            data = lectura["data"]
        # solo los robots que esta sesión puede ver: uno con contraseña no enseña nada hasta desbloquearlo
        seen = set(visible(req))
        out = [s for s in data if robot_of(s["entity_id"].split(".", 1)[1]) in seen]
        # el receptor va con el McCulloch: si ese robot está cerrado, tampoco se ve
        out += proxy_states(data, proxy) if PREFIX in seen else []
        return web.json_response([slim(s) for s in out])

    async def salud(req):
        """Para el despliegue y la vigilancia: ¿sirve y llega a HA? Sin PIN y sin datos del robot."""
        ha_ok = False
        if token:
            try:
                async with req.app["http"].get(f"{ha}/api/", timeout=ClientTimeout(total=5)) as r:
                    ha_ok = r.status == 200
            except (ClientError, TimeoutError):
                pass
        return web.json_response({"ok": True, "ha": ha_ok}, status=200 if ha_ok else 503)

    def unreachable(e: Exception):
        LOG.warning("No llego a Home Assistant: %s", type(e).__name__)
        return web.json_response({"error": "No llego a Home Assistant"}, status=502)

    async def body_of(req) -> dict:
        try:
            body = await req.json()
        except ValueError:
            return {}
        return body if isinstance(body, dict) else {}

    async def ha_json(r):
        """Cuerpo de una respuesta de HA; sus errores 401/500 vienen en texto plano y no deben dar un 500 nuestro."""
        try:
            return await r.json(content_type=None) if r.content_length != 0 else {}
        except ValueError:
            return {}

    async def servicio(req):
        if not token:
            return no_token()
        body = await body_of(req)
        domain, service, entity = body.get("domain"), body.get("service"), body.get("entity_id")
        if ((domain, service) not in ALLOWED or not isinstance(entity, str)
                or not ENTITY_RE.fullmatch(entity) or not entity.startswith(f"{domain}.")):
            return web.json_response({"error": "orden no permitida"}, status=403)
        if not is_open(req, robot_of(entity.split(".", 1)[1])):
            return locked_resp()
        data = {"entity_id": entity}
        if domain == "number":
            try:
                v = float(body.get("value"))
            except (TypeError, ValueError):
                v = float("nan")
            if not math.isfinite(v):
                return web.json_response({"error": "valor no válido"}, status=400)
            data["value"] = v  # el rango lo comprueba HA con el mínimo y máximo de la entidad
        elif domain == "select":
            opt = body.get("option")
            if not isinstance(opt, str) or not 0 < len(opt) <= 40:
                return web.json_response({"error": "opción no válida"}, status=400)
            data["option"] = opt
        if await sin_robot(req, entity):
            return web.json_response({"ok": False, "error": "El robot no está conectado y la orden NO se ha mandado"}, status=502)
        ok, msg = await ha_call(req, domain, service, data)
        return web.json_response({"ok": ok, **({"error": msg} if msg else {})}, status=200 if ok else 502)

    async def sin_robot(req, entity: str) -> bool:
        """HA contesta 200 a una orden para una entidad no disponible, pero no la manda: la app decía «En pausa ✓»."""
        try:
            async with req.app["http"].get(f"{ha}/api/states/{entity}", timeout=ClientTimeout(total=10)) as r:
                s = await ha_json(r) if r.status == 200 else None
        except (ClientError, TimeoutError):
            return False  # no se sabe: se manda, y si HA no contesta ya lo dirá la propia orden
        return isinstance(s, dict) and s.get("state") == "unavailable"

    async def ha_call(req, domain: str, service: str, data: dict, timeout: float = 90) -> tuple[bool, str | None]:
        """Un servicio de HA: (hecho, mensaje de error de HA si lo hay)."""
        try:
            return await _ha_call(req, domain, service, data, timeout)
        finally:
            lectura["t"] = -1e9  # tras una orden, la próxima lectura es nueva

    async def _ha_call(req, domain: str, service: str, data: dict, timeout: float) -> tuple[bool, str | None]:
        try:
            async with req.app["http"].post(f"{ha}/api/services/{domain}/{service}", json=data,
                                            timeout=ClientTimeout(total=timeout)) as r:
                if r.status == 200:
                    return True, None
                j = await ha_json(r)
                return False, (j.get("message") if isinstance(j, dict) else None) or f"HA respondió {r.status}"
        except (ClientError, TimeoutError) as e:
            LOG.warning("No llego a Home Assistant: %s", type(e).__name__)
            return False, "No llego a Home Assistant"

    def robot_of_body(body: dict) -> str | None:
        """Robot de la orden: el que pide la app (campo r) o, en apps viejas que no lo mandan, el primero."""
        rid = body.get("r", PREFIX)
        return rid if rid in ids else None

    async def programacion(req):
        """Valida lo basico y pide a HA que grabe la programacion en el robot."""
        if not token:
            return no_token()
        body = await body_of(req)
        rid = robot_of_body(body)
        if not rid:
            return web.json_response({"error": "robot desconocido"}, status=400)
        if not is_open(req, rid):
            return locked_resp()
        tasks = body.get("tasks")
        if kinds[rid] == "landroid":  # la nube de Worx tarda minutos por franja y varias seguidas se pisan (probado 09/10)
            return web.json_response({"error": "El horario del Landroid se cambia desde la app de Worx"}, status=400)
        if not isinstance(tasks, list) or len(tasks) > 15:
            return web.json_response({"error": "programacion no valida"}, status=400)
        clean = []
        for t in tasks:
            if not isinstance(t, dict):
                return web.json_response({"error": "tarea no valida"}, status=400)
            days = t.get("days", [])
            clean.append({"start": str(t.get("start", "")), "end": str(t.get("end", "")),
                          "days": [str(d) for d in days] if isinstance(days, list) else []})
        url = f"{ha}/api/services/mcculloch_rob/set_schedule?return_response"
        try:
            # grabar 15 turnos por Bluetooth puede pasar de 20 s: este pide más margen
            async with req.app["http"].post(url, json={"tasks": clean}, timeout=ClientTimeout(total=90)) as r:
                data = await ha_json(r)
                if r.status != 200:
                    msg = data.get("message") if isinstance(data, dict) else None
                    return web.json_response({"error": msg or f"HA respondio {r.status}"}, status=400 if r.status == 400 else 502)
        except (ClientError, TimeoutError) as e:
            return unreachable(e)
        return web.json_response({"ok": True, "tasks": ((data or {}).get("service_response") or {}).get("tasks")})

    async def franja(req):
        """Landroid: UNA franja cada vez (añadir, cambiar o quitar). La nube de Worx tarda minutos en aplicarla y dos
        órdenes seguidas se pisan, así que no hay «grabar el horario entero»: la app espera a ver cada cambio hecho."""
        if not token:
            return no_token()
        body = await body_of(req)
        rid = robot_of_body(body)
        if not rid or kinds[rid] != "landroid":
            return web.json_response({"error": "solo para el Landroid"}, status=400)
        if not is_open(req, rid):
            return locked_resp()
        hhmm = re.compile(r"([01]\d|2[0-3]):[0-5]\d")
        op, day, start = body.get("op"), body.get("day"), str(body.get("start", ""))
        if op not in ("add", "edit", "delete") or day not in WEEK or not hhmm.fullmatch(start):
            return web.json_response({"error": "franja no válida"}, status=400)
        data = {"entity_id": f"lawn_mower.{rid}"}
        if op == "delete":
            service, data["day"], data["start"] = "delete_schedule", day, start
        else:
            try:
                minutes = int(body.get("duration"))
            except (TypeError, ValueError, OverflowError):  # OverflowError: un «1e999» del cliente
                minutes = 0
            if not 1 <= minutes <= 1440 - (int(start[:2]) * 60 + int(start[3:])):
                return web.json_response({"error": "la hora de fin tiene que ser después del inicio (y el mismo día)"}, status=400)
            data.update(start=start, duration=minutes, boundary=bool(body.get("boundary")))
            if op == "add":
                service, data["days"] = "add_schedule", [day]
            else:
                cur_day, cur_start = body.get("current_day"), str(body.get("current_start", ""))
                if cur_day not in WEEK or not hhmm.fullmatch(cur_start):
                    return web.json_response({"error": "franja no válida"}, status=400)
                service = "edit_schedule"
                data.update(current_day=cur_day, current_start=cur_start, day=day)
        ok, msg = await ha_call(req, "landroid_cloud", service, data, 60)
        return web.json_response({"ok": True} if ok else {"error": msg}, status=200 if ok else 502)

    async def durante(req):
        """Cortar o aparcar durante N horas: servicios propios de la integración (McCulloch) o corte puntual (Landroid)."""
        if not token:
            return no_token()
        body = await body_of(req)
        rid = robot_of_body(body)
        if not rid:
            return web.json_response({"error": "robot desconocido"}, status=400)
        if not is_open(req, rid):
            return locked_resp()
        if kinds[rid] == "landroid":
            try:
                minutes = round(float(body.get("horas")) * 60)
            except (TypeError, ValueError, OverflowError):
                minutes = 0
            if body.get("accion") != "cortar" or not 10 <= minutes <= 120:  # lo que admite su «one-time schedule»
                return web.json_response({"error": "El Landroid corta de 10 min a 2 h seguidas"}, status=400)
            ok, msg = await ha_call(req, "landroid_cloud", "ots",
                                    {"entity_id": f"lawn_mower.{rid}", "runtime": minutes, "boundary": bool(body.get("bordes"))}, 60)
            return web.json_response({"ok": True} if ok else {"error": msg}, status=200 if ok else 502)
        service = {"cortar": "mow_for", "aparcar": "park_for"}.get(body.get("accion"))
        try:
            hours = float(body.get("horas"))
        except (TypeError, ValueError):
            hours = 0
        if not service or not 0.5 <= hours <= (24 if service == "mow_for" else 168):
            return web.json_response({"error": "orden no valida"}, status=400)
        try:
            async with req.app["http"].post(f"{ha}/api/services/mcculloch_rob/{service}", json={"hours": hours},
                                            timeout=ClientTimeout(total=90)) as r:
                if r.status != 200:
                    data = await ha_json(r)
                    msg = data.get("message") if isinstance(data, dict) else None
                    return web.json_response({"error": msg or f"HA respondio {r.status}"}, status=502)
        except (ClientError, TimeoutError) as e:
            return unreachable(e)
        return web.json_response({"ok": True})

    async def historial(req):
        if not token:
            return no_token()
        try:  # ?d=7 para la semana; acotado para no pedir a HA meses de historial
            days = min(7, max(1, int(req.query.get("d", "1"))))
        except ValueError:
            days = 1
        now = datetime.now(UTC)
        start = (now - timedelta(days=days)).isoformat()
        rid = req.query.get("r") if req.query.get("r") in ids else PREFIX
        if not is_open(req, rid):
            return locked_resp()
        if req.query.get("e") == "errores":  # avisos de avería: la gráfica de paradas por día
            entity = f"sensor.{rid}_error"
        elif req.query.get("e") == "contador" and kinds[rid] == "mcculloch":
            # horas de corte que cuenta el propio robot: suben aunque esté sin conexión, así se sabe lo cortado a ciegas
            entity = f"sensor.{rid}_tiempo_total_cortando"
        elif req.query.get("e") in ("reinicios", "vueltas") and kinds[rid] == "mcculloch":
            # contadores de las automatizaciones de HA (receptor reiniciado solo / sacado de «aparcado» en su horario)
            entity = f"counter.{rid}_" + {"reinicios": "reinicios_receptor", "vueltas": "vueltas_programacion"}[req.query["e"]]
        elif req.query.get("e") != "actividad":
            entity = f"sensor.{rid}_bateria"
        elif kinds[rid] == "landroid":  # Landroid no tiene sensor de actividad: su estado sale del cortacésped
            entity = f"lawn_mower.{rid}"
        else:
            entity = f"sensor.{rid}_actividad"
        url = f"{ha}/api/history/period/{start}"
        # end_time siempre: sin él HA corta en inicio + 1 día, y la semana traía solo el primer día (el último
        # estado de ese día se estiraba hasta hoy: 6 días «cortando» = más de 100 h, o 0 h si era «en la base»)
        # la actividad del McCulloch se queda con su último valor sin conexión (es un sensor): se pide también el
        # cortacésped, que sí pasa a «unavailable», para no contar horas «cortando» con el robot lejos o sin batería
        live = f"lawn_mower.{rid}" if entity.endswith("_actividad") else None
        params = {"filter_entity_id": f"{entity},{live}" if live else entity, "end_time": now.isoformat(),
                  "minimal_response": "", "no_attributes": ""}
        try:
            async with req.app["http"].get(url, params=params) as r:
                if r.status != 200:  # un fallo de HA no es «sin historial»: la app no debe pintar «nada cortado»
                    return web.json_response({"error": f"HA respondió {r.status}"}, status=502)
                data = await ha_json(r)
        except (ClientError, TimeoutError) as e:
            return unreachable(e)
        series = {s[0].get("entity_id"): [{"t": p["last_changed"], "v": p["state"]} for p in s]
                  for s in data if isinstance(s, list) and s}
        pts = series.get(entity, [])
        return web.json_response(cut_offline(pts, series.get(live, [])) if live else pts)

    @web.middleware
    async def https_y_gzip(req, handler):
        # entrada desde internet por http (Cloudflare lo deja pasar): a https, que el PIN no viaje en claro
        if req.headers.get("CF-Connecting-IP") and req.headers.get("X-Forwarded-Proto") == "http" and req.method == "GET":
            raise web.HTTPPermanentRedirect(f"https://{req.host}{req.path_qs}")
        resp = await handler(req)
        # comprimido (la página pasa de 248 a 78 KB): por internet ya lo hace Cloudflare, en la red de casa nadie
        if isinstance(resp, web.Response) and resp.status == 200 and resp.body and len(resp.body) > 1000:
            resp.enable_compression()
        return resp

    async def cabeceras(req, resp):
        """En TODA respuesta, también las de error (404, 405, 500), que no pasan por el final de los middlewares."""
        # Cloudflare guarda los estaticos 4 h por defecto: que revalide siempre.
        if not req.path.startswith("/api/"):
            resp.headers["Cache-Control"] = "no-cache"
        else:  # nada de datos del robot en cachés (de Cloudflare, del navegador ni de un proxy)
            resp.headers.setdefault("Cache-Control", "no-store")
        resp.headers.update(SECURITY_HEADERS)
        resp.headers.setdefault("Content-Security-Policy", csp())
        resp.headers.popall("Server", None)  # sin decir qué programa ni qué versión corre aquí

    # lo más grande que llega es la lista de avisos de la otra Pi (unos 30 KB)
    app = web.Application(middlewares=[https_y_gzip, auth], client_max_size=128 * 1024)
    app.on_response_prepare.append(cabeceras)
    app.router.add_get("/api/sesion", sesion)
    app.router.add_post("/api/login", login)
    app.router.add_post("/api/logout", logout)
    app.on_startup.append(on_startup)
    app.on_cleanup.append(on_cleanup)
    app.router.add_get("/", index)
    app.router.add_get("/api/estado", estado)
    app.router.add_get("/api/robots", lista)
    app.router.add_post("/api/robots/nombre", nombre)
    app.router.add_post("/api/robots/clave", clave)
    app.router.add_post("/api/robots/abrir", abrir)
    app.router.add_post("/api/robots/cerrar", cerrar)
    app.router.add_post("/api/robots/peer", cfg_from_peer)
    app.router.add_get("/api/salud", salud)

    # versión de la app = huella de sus archivos: si cambia tras un despliegue, la app abierta se recarga sola
    files = [HERE / "robot" / n for n in ("index.html", "sw.js")]
    version = hashlib.sha256(b"".join(f.read_bytes() for f in files if f.exists())).hexdigest()[:12]
    app.router.add_get("/api/version", lambda _: web.json_response({"v": version}, headers={"Cache-Control": "no-store"}))

    from push import setup_push  # avisos de la web app (Web Push)
    app["push"] = setup_push(app, HERE, ha, token, robots, secret,
                             tag=pin_tag,
                             info=lambda: {r["id"]: {"name": rname(r["id"]), "locked": bool(lock_of(r["id"]))} for r in robots},
                             visible=visible)
    app.router.add_post("/api/servicio", servicio)
    app.router.add_get("/api/historial", historial)
    app.router.add_post("/api/programacion", programacion)
    app.router.add_post("/api/durante", durante)
    app.router.add_post("/api/franja", franja)

    async def sw(_):
        return web.FileResponse(HERE / "robot" / "sw.js", headers={"Cache-Control": "no-cache",
                                                                    "Content-Type": "text/javascript"})

    app.router.add_get("/sw.js", sw)
    app.router.add_static("/static/", HERE / "robot", show_index=False)
    return app


if __name__ == "__main__":
    if "--hash" in sys.argv:  # pide la contraseña (o la lee de la entrada) y escribe la línea para robot_app.env
        import getpass
        clave = getpass.getpass("Contraseña: ") if sys.stdin.isatty() else sys.stdin.buffer.read().decode().rstrip("\r\n")
        if not 8 <= len(clave) <= 256:
            sys.exit("La contraseña necesita entre 8 y 256 caracteres")
        print(f"APP_PASS_HASH='{hash_clave(clave)}'")  # con comillas simples: Docker cambiaría los $
        sys.exit()
    load_env()
    web.run_app(make_app(), host="0.0.0.0", port=int(os.environ.get("PORT", "8106")))
