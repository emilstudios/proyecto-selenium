from pages.productos_page import ProductosPage


def test_hu3_leer_camino_feliz(sesion):
    """HU3 aceptación: la lista muestra productos y la búsqueda filtra."""
    p = ProductosPage(sesion)
    p.crear("Laptop", "500")
    p.crear("Mouse", "20")
    assert "Laptop" in p.nombres() and "Mouse" in p.nombres()

    p.buscar("Lap")
    assert p.nombres() == ["Laptop"]


def test_hu3_leer_negativo(sesion):
    """HU3 rechazo: búsqueda sin coincidencias muestra 'Sin datos'."""
    p = ProductosPage(sesion)
    p.crear("Laptop", "500")
    p.buscar("zzzz")
    assert p.hay_sin_datos()
    assert p.nombres() == []


def test_hu3_leer_limites(sesion):
    """HU3 límites: búsqueda vacía muestra todos los productos."""
    p = ProductosPage(sesion)
    p.crear("Laptop", "500")
    p.crear("Mouse", "20")
    p.buscar("")
    assert sorted(p.nombres()) == ["Laptop", "Mouse"]