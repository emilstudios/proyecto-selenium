from pages.productos_page import ProductosPage


def test_hu2_crear_camino_feliz(sesion):
    """HU2 aceptación: producto válido se crea y aparece en la tabla."""
    p = ProductosPage(sesion)
    p.crear("Laptop", "500")
    assert "Producto creado correctamente" in p.mensaje()
    assert "Laptop" in p.nombres()


def test_hu2_crear_negativo(sesion):
    """HU2 rechazo: nombre vacío no se guarda."""
    p = ProductosPage(sesion)
    p.crear("", "500")
    assert "El nombre es obligatorio" in p.mensaje()
    assert p.hay_sin_datos()


def test_hu2_crear_limites(sesion):
    """HU2 límites: 50 caracteres y precio 999999 se aceptan; 51 se rechaza."""
    p = ProductosPage(sesion)
    nombre_max = "N" * 50
    p.crear(nombre_max, "999999")
    assert "Producto creado correctamente" in p.mensaje()
    assert nombre_max in p.nombres()

    p.crear("N" * 51, "10")
    assert "no puede exceder 50 caracteres" in p.mensaje()
    assert ("N" * 51) not in p.nombres()