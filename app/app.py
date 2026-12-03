from flask import Flask, request, redirect, session, render_template_string
import sqlite3, os

app = Flask(__name__)
app.secret_key = "clave-secreta"
DB = os.path.join(os.path.dirname(__file__), "productos.db")

def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

with db() as c:
    c.execute("CREATE TABLE IF NOT EXISTS productos (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, precio REAL)")

BASE = """
<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Gestor de Productos</title>
<style>
:root{color-scheme:light}
*{box-sizing:border-box}
body{font-family:'Segoe UI',Arial,sans-serif;background:linear-gradient(135deg,#eef2ff,#f8fafc);
  margin:0;padding:40px 16px;color:#1f2937}
body>*{max-width:760px;margin-left:auto;margin-right:auto}
h2{margin:0 0 6px;font-size:28px;color:#1e3a8a}
h3{margin:28px 0 10px;font-size:18px;color:#374151}
form{margin:0}
input{width:100%;max-width:340px;padding:10px 12px;margin:6px 0;border:1px solid #cbd5e1;
  border-radius:8px;font-size:15px;background:#fff;color:#111827;transition:.2s}
input:focus{outline:none;border-color:#4f46e5;box-shadow:0 0 0 3px rgba(79,70,229,.2)}
button{padding:10px 18px;border:none;border-radius:8px;font-size:14px;font-weight:600;
  cursor:pointer;background:#4f46e5;color:#fff;transition:.2s}
button:hover{background:#4338ca;transform:translateY(-1px)}
td button{background:#ef4444;padding:6px 12px;font-size:13px}
td button:hover{background:#dc2626}
#btn-buscar{background:#0ea5e9}
#btn-buscar:hover{background:#0284c7}
a{color:#4f46e5;text-decoration:none;font-weight:600}
a:hover{text-decoration:underline}
#logout{float:right;background:#e0e7ff;padding:8px 14px;border-radius:8px}
#logout:hover{background:#c7d2fe;text-decoration:none}
td a{background:#dbeafe;padding:5px 12px;border-radius:6px;font-size:13px;margin-right:4px}
#volver{display:inline-block;margin-top:14px}
.error{color:#b91c1c;background:#fee2e2;padding:10px 14px;border-radius:8px;margin:12px 0}
.ok{color:#166534;background:#dcfce7;padding:10px 14px;border-radius:8px;margin:12px 0}
#mensaje:empty{display:none}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden;
  box-shadow:0 4px 14px rgba(0,0,0,.08);margin-top:16px}
th{background:#4f46e5;color:#fff;padding:12px;text-align:left}
td{padding:10px 12px;border-bottom:1px solid #e5e7eb}
tr:nth-child(even) td{background:#f8fafc}
tr:hover td{background:#eef2ff}
#sin-datos{text-align:center;color:#6b7280;padding:24px}
form[method=post]:not([action]){background:#fff;padding:18px;border-radius:12px;
  box-shadow:0 4px 14px rgba(0,0,0,.08)}
</style>
</head><body>{{ body|safe }}</body></html>
"""

def page(body):
    return render_template_string(BASE, body=body)

@app.route("/", methods=["GET"])
def index():
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        u, p = request.form.get("usuario", ""), request.form.get("clave", "")
        if len(u) > 50 or len(p) > 50:
            msg = "Credenciales inválidas: longitud máxima 50"
        elif u == "admin" and p == "admin123":
            session["user"] = u
            return redirect("/dashboard")
        else:
            msg = "Credenciales inválidas"
    return page(f"""<h2>Login</h2><form method="post">
    <input id="usuario" name="usuario" placeholder="Usuario"><br>
    <input id="clave" name="clave" type="password" placeholder="Clave"><br>
    <button id="btn-login" type="submit">Entrar</button></form>
    <p id="mensaje" class="error">{msg}</p>""")

def validar(nombre, precio):
    if not nombre.strip():
        return "El nombre es obligatorio"
    if len(nombre) > 50:
        return "El nombre no puede exceder 50 caracteres"
    try:
        p = float(precio)
    except ValueError:
        return "El precio debe ser numérico"
    if p < 0 or p > 999999:
        return "El precio debe estar entre 0 y 999999"
    return None

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")
    msg, cls = "", "error"
    if request.method == "POST":
        nombre, precio = request.form.get("nombre", ""), request.form.get("precio", "")
        err = validar(nombre, precio)
        if err:
            msg = err
        else:
            with db() as c:
                c.execute("INSERT INTO productos (nombre, precio) VALUES (?,?)", (nombre.strip(), float(precio)))
            msg, cls = "Producto creado correctamente", "ok"
    q = request.args.get("q", "")
    with db() as c:
        filas = c.execute("SELECT * FROM productos WHERE nombre LIKE ?", (f"%{q}%",)).fetchall()
    rows = "".join(
        f"""<tr><td>{f['id']}</td><td class="nombre">{f['nombre']}</td><td>{f['precio']}</td>
        <td><a id="editar-{f['id']}" href="/editar/{f['id']}">Editar</a>
        <form method="post" action="/eliminar/{f['id']}" style="display:inline" onsubmit="return confirm('¿Eliminar?')">
        <button id="eliminar-{f['id']}">Eliminar</button></form></td></tr>"""
        for f in filas)
    if not filas:
        rows = '<tr><td colspan="4" id="sin-datos">Sin datos</td></tr>'
    return page(f"""<h2>Dashboard</h2><a id="logout" href="/logout">Salir</a>
    <h3>Nuevo producto</h3><form method="post">
    <input id="nombre" name="nombre" placeholder="Nombre"><br>
    <input id="precio" name="precio" placeholder="Precio"><br>
    <button id="btn-crear">Crear</button></form>
    <p id="mensaje" class="{cls}">{msg}</p>
    <form method="get"><input id="buscar" name="q" value="{q}" placeholder="Buscar">
    <button id="btn-buscar">Buscar</button></form>
    <table id="tabla"><tr><th>ID</th><th>Nombre</th><th>Precio</th><th>Acciones</th></tr>{rows}</table>""")

@app.route("/editar/<int:pid>", methods=["GET", "POST"])
def editar(pid):
    if "user" not in session:
        return redirect("/login")
    msg = ""
    with db() as c:
        p = c.execute("SELECT * FROM productos WHERE id=?", (pid,)).fetchone()
    if request.method == "POST":
        nombre, precio = request.form.get("nombre", ""), request.form.get("precio", "")
        err = validar(nombre, precio)
        if err:
            msg = err
        else:
            with db() as c:
                c.execute("UPDATE productos SET nombre=?, precio=? WHERE id=?", (nombre.strip(), float(precio), pid))
            return redirect("/dashboard")
    return page(f"""<h2>Editar producto</h2><form method="post">
    <input id="nombre" name="nombre" value="{p['nombre']}"><br>
    <input id="precio" name="precio" value="{p['precio']}"><br>
    <button id="btn-guardar">Guardar</button></form>
    <p id="mensaje" class="error">{msg}</p><a id="volver" href="/dashboard">Volver</a>""")

@app.route("/eliminar/<int:pid>", methods=["POST"])
def eliminar(pid):
    if "user" in session:
        with db() as c:
            c.execute("DELETE FROM productos WHERE id=?", (pid,))
    return redirect("/dashboard")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(port=5000, debug=False)