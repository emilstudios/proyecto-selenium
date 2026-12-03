from pages.productos_page import ProductosPage


def test_hu5_eliminar_camino_feliz(sesion):
    """HU5 aceptación: al confirmar, el producto desaparece."""
    p = ProductosPage(sesion)
    p.crear("Laptop", "500")
    p.crear("Mouse", "20")
    pid = p.id_de("Laptop")
    p.eliminar(pid, aceptar=True)
    assert "Laptop" not in p.nombres()
    assert "Mouse" in p.nombres()


def test_hu5_eliminar_negativo(sesion):
    """HU5 rechazo: al cancelar, el producto permanece."""
    p = ProductosPage(sesion)
    p.crear("Laptop", "500")
    pid = p.id_de("Laptop")
    p.eliminar(pid, aceptar=False)
    assert "Laptop" in p.nombres()


def test_hu5_eliminar_limites(sesion):
    """HU5 límites: eliminar el único producto deja 'Sin datos'."""
    p = ProductosPage(sesion)
    p.crear("Laptop", "500")
    pid = p.id_de("Laptop")
    p.eliminar(pid, aceptar=True)
    assert p.hay_sin_datos()