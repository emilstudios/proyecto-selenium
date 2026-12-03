from pages.productos_page import ProductosPage


def test_hu4_actualizar_camino_feliz(sesion):
    """HU4 aceptación: datos válidos actualizan el producto."""
    p = ProductosPage(sesion)
    p.crear("Laptop", "500")
    pid = p.id_de("Laptop")
    p.editar(pid, "Laptop Pro", "900")
    assert "Laptop Pro" in p.nombres()
    assert "Laptop" not in p.nombres()


def test_hu4_actualizar_negativo(sesion):
    """HU4 rechazo: nombre vacío no actualiza."""
    p = ProductosPage(sesion)
    p.crear("Laptop", "500")
    pid = p.id_de("Laptop")
    p.editar(pid, "", "900")
    assert "El nombre es obligatorio" in p.mensaje()
    p.abrir()
    assert p.nombres() == ["Laptop"]


def test_hu4_actualizar_limites(sesion):
    """HU4 límites: precio 0 y nombre de 50 caracteres se aceptan."""
    p = ProductosPage(sesion)
    p.crear("Laptop", "500")
    pid = p.id_de("Laptop")
    nombre_max = "M" * 50
    p.editar(pid, nombre_max, "0")
    assert nombre_max in p.nombres()