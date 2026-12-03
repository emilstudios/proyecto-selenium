from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException

URL_BASE = "http://localhost:5000"


class ProductosPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(
            driver, 10, ignored_exceptions=(StaleElementReferenceException,)
        )

    # ---------- utilidades ----------
    def _listo(self):
        """Espera a que la página termine de cargar."""
        self.wait.until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )

    def _leer(self, funcion):
        """Ejecuta una lectura y la reintenta si la página cambió a mitad."""
        return self.wait.until(lambda d: (funcion(),))[0]

    def _escribir(self, id_campo, texto):
        def accion(d):
            campo = d.find_element(By.ID, id_campo)
            campo.clear()
            campo.send_keys(texto)
            return True
        self.wait.until(accion)

    def _clic_y_esperar(self, id_boton):
        self._listo()
        # Marca la página actual; cuando se recargue, la marca desaparece
        self.driver.execute_script("window.__marca = true;")
        self.driver.find_element(By.ID, id_boton).click()
        self.wait.until(
            lambda d: d.execute_script("return window.__marca !== true;")
        )
        self._listo()
    # ---------- acciones ----------
    def abrir(self):
        self.driver.get(f"{URL_BASE}/dashboard")
        self.wait.until(EC.presence_of_element_located((By.ID, "tabla")))
        self._listo()

    def crear(self, nombre, precio):
        self._listo()
        self._escribir("nombre", nombre)
        self._escribir("precio", precio)
        self._clic_y_esperar("btn-crear")

    def buscar(self, texto):
        self._listo()
        self._escribir("buscar", texto)
        self._clic_y_esperar("btn-buscar")

    def mensaje(self):
        return self._leer(lambda: self.driver.find_element(By.ID, "mensaje").text)

    def nombres(self):
        return self._leer(
            lambda: [e.text for e in self.driver.find_elements(By.CSS_SELECTOR, "td.nombre")]
        )

    def hay_sin_datos(self):
        return self._leer(
            lambda: len(self.driver.find_elements(By.ID, "sin-datos")) > 0
        )

    def id_de(self, nombre):
        """Devuelve el id del producto con ese nombre (None si no existe)."""
        def buscar_id():
            for fila in self.driver.find_elements(By.CSS_SELECTOR, "#tabla tr"):
                celdas = fila.find_elements(By.TAG_NAME, "td")
                if len(celdas) >= 2 and celdas[1].text == nombre:
                    return celdas[0].text
            return None
        return self._leer(buscar_id)

    def editar(self, pid, nombre, precio):
        self._listo()
        self.driver.find_element(By.ID, f"editar-{pid}").click()
        self.wait.until(EC.presence_of_element_located((By.ID, "btn-guardar")))
        self._listo()
        self._escribir("nombre", nombre)
        self._escribir("precio", precio)
        self._clic_y_esperar("btn-guardar")

    def eliminar(self, pid, aceptar=True):
        self._listo()
        self.driver.execute_script("window.__marca = true;")
        self.driver.find_element(By.ID, f"eliminar-{pid}").click()
        alerta = self.wait.until(EC.alert_is_present())
        if aceptar:
            alerta.accept()
            self.wait.until(
                lambda d: d.execute_script("return window.__marca !== true;")
            )
            self._listo()
        else:
            alerta.dismiss()