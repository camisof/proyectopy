"""
Sistema de Gestión de Inventario
Base de datos: inventario.db (SQLite)
Autor: Generado con Python + colorama
"""

import sqlite3
from colorama import init, Fore, Back, Style

# Inicializar colorama para compatibilidad multiplataforma
init(autoreset=True)

# ─────────────────────────────────────────────
# CONFIGURACIÓN Y CONEXIÓN A LA BASE DE DATOS
# ─────────────────────────────────────────────

DB_NAME = "inventario.db"


def conectar():
    """Crea y retorna una conexión a la base de datos SQLite."""
    return sqlite3.connect(DB_NAME)


def crear_tabla():
    """
    Crea la tabla 'productos' si no existe.
    Define las columnas: id, nombre, descripcion, cantidad, precio, categoria.
    """
    with conectar() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre      TEXT    NOT NULL,
                descripcion TEXT,
                cantidad    INTEGER NOT NULL,
                precio      REAL    NOT NULL,
                categoria   TEXT
            )
        """)


# ─────────────────────────────────────────────
# FUNCIONES CRUD
# ─────────────────────────────────────────────

def registrar_producto():
    """Solicita datos al usuario e inserta un nuevo producto en la base de datos."""
    print(Fore.CYAN + "\n─── Registrar nuevo producto ───")

    nombre = input(Fore.WHITE + "Nombre       : ").strip()
    if not nombre:
        print(Fore.RED + "El nombre no puede estar vacío.")
        return

    descripcion = input("Descripción  : ").strip()
    categoria   = input("Categoría    : ").strip()

    try:
        cantidad = int(input("Cantidad     : "))
        precio   = float(input("Precio       : "))
    except ValueError:
        print(Fore.RED + "Cantidad y precio deben ser valores numéricos.")
        return

    with conectar() as conn:
        conn.execute(
            "INSERT INTO productos (nombre, descripcion, cantidad, precio, categoria) VALUES (?, ?, ?, ?, ?)",
            (nombre, descripcion, cantidad, precio, categoria)
        )
    print(Fore.GREEN + "✔ Producto registrado correctamente.")


def ver_productos():
    """Muestra todos los productos almacenados en la base de datos."""
    print(Fore.CYAN + "\n─── Lista de productos ───")

    with conectar() as conn:
        filas = conn.execute("SELECT * FROM productos ORDER BY id").fetchall()

    if not filas:
        print(Fore.YELLOW + "No hay productos registrados.")
        return

    _imprimir_tabla(filas)


def actualizar_producto():
    """Permite modificar los datos de un producto existente, identificado por su ID."""
    print(Fore.CYAN + "\n─── Actualizar producto ───")

    try:
        pid = int(input(Fore.WHITE + "ID del producto a actualizar: "))
    except ValueError:
        print(Fore.RED + "ID inválido.")
        return

    with conectar() as conn:
        fila = conn.execute("SELECT * FROM productos WHERE id = ?", (pid,)).fetchone()

    if not fila:
        print(Fore.RED + f"No se encontró ningún producto con ID {pid}.")
        return

    print(Fore.YELLOW + "Deja el campo en blanco para mantener el valor actual.")
    print(f"  Nombre actual      : {fila[1]}")
    print(f"  Descripción actual : {fila[2]}")
    print(f"  Cantidad actual    : {fila[3]}")
    print(f"  Precio actual      : {fila[4]}")
    print(f"  Categoría actual   : {fila[5]}")

    nombre      = input("Nuevo nombre      : ").strip() or fila[1]
    descripcion = input("Nueva descripción : ").strip() or fila[2]
    categoria   = input("Nueva categoría   : ").strip() or fila[5]

    raw_cant = input("Nueva cantidad    : ").strip()
    raw_prec = input("Nuevo precio      : ").strip()

    try:
        cantidad = int(raw_cant)   if raw_cant else fila[3]
        precio   = float(raw_prec) if raw_prec else fila[4]
    except ValueError:
        print(Fore.RED + "Cantidad y precio deben ser valores numéricos.")
        return

    with conectar() as conn:
        conn.execute(
            "UPDATE productos SET nombre=?, descripcion=?, cantidad=?, precio=?, categoria=? WHERE id=?",
            (nombre, descripcion, cantidad, precio, categoria, pid)
        )
    print(Fore.GREEN + "✔ Producto actualizado correctamente.")


def eliminar_producto():
    """Elimina un producto de la base de datos según su ID."""
    print(Fore.CYAN + "\n─── Eliminar producto ───")

    try:
        pid = int(input(Fore.WHITE + "ID del producto a eliminar: "))
    except ValueError:
        print(Fore.RED + "ID inválido.")
        return

    with conectar() as conn:
        fila = conn.execute("SELECT nombre FROM productos WHERE id = ?", (pid,)).fetchone()

    if not fila:
        print(Fore.RED + f"No se encontró ningún producto con ID {pid}.")
        return

    confirmacion = input(Fore.YELLOW + f"¿Eliminar '{fila[0]}'? (s/n): ").strip().lower()
    if confirmacion != "s":
        print("Operación cancelada.")
        return

    with conectar() as conn:
        conn.execute("DELETE FROM productos WHERE id = ?", (pid,))
    print(Fore.GREEN + "✔ Producto eliminado correctamente.")


# ─────────────────────────────────────────────
# BÚSQUEDA
# ─────────────────────────────────────────────

def buscar_producto():
    """
    Permite buscar productos por:
      1. ID exacto
      2. Nombre (búsqueda parcial, sin distinción de mayúsculas)
      3. Categoría (búsqueda parcial, sin distinción de mayúsculas)
    """
    print(Fore.CYAN + "\n─── Buscar producto ───")
    print("  1. Por ID")
    print("  2. Por nombre")
    print("  3. Por categoría")

    opcion = input(Fore.WHITE + "Selecciona una opción: ").strip()

    if opcion == "1":
        try:
            pid = int(input("ID: "))
        except ValueError:
            print(Fore.RED + "ID inválido.")
            return
        with conectar() as conn:
            filas = conn.execute("SELECT * FROM productos WHERE id = ?", (pid,)).fetchall()

    elif opcion == "2":
        nombre = input("Nombre (parcial): ").strip()
        with conectar() as conn:
            filas = conn.execute(
                "SELECT * FROM productos WHERE nombre LIKE ?", (f"%{nombre}%",)
            ).fetchall()

    elif opcion == "3":
        categoria = input("Categoría (parcial): ").strip()
        with conectar() as conn:
            filas = conn.execute(
                "SELECT * FROM productos WHERE categoria LIKE ?", (f"%{categoria}%",)
            ).fetchall()

    else:
        print(Fore.RED + "Opción no válida.")
        return

    if not filas:
        print(Fore.YELLOW + "No se encontraron productos con ese criterio.")
    else:
        _imprimir_tabla(filas)


# ─────────────────────────────────────────────
# REPORTE DE STOCK BAJO
# ─────────────────────────────────────────────

def reporte_stock_bajo():
    """
    Muestra todos los productos cuya cantidad disponible
    es menor o igual al límite ingresado por el usuario.
    """
    print(Fore.CYAN + "\n─── Reporte de stock bajo ───")

    try:
        limite = int(input(Fore.WHITE + "Ingresa el límite de cantidad: "))
    except ValueError:
        print(Fore.RED + "Valor inválido.")
        return

    with conectar() as conn:
        filas = conn.execute(
            "SELECT * FROM productos WHERE cantidad <= ? ORDER BY cantidad", (limite,)
        ).fetchall()

    if not filas:
        print(Fore.GREEN + f"✔ Ningún producto tiene stock igual o inferior a {limite}.")
    else:
        print(Fore.YELLOW + f"Productos con cantidad ≤ {limite}:")
        _imprimir_tabla(filas)


# ─────────────────────────────────────────────
# HELPERS DE PRESENTACIÓN
# ─────────────────────────────────────────────

def _imprimir_tabla(filas):
    """
    Imprime los productos en formato de tabla con encabezados coloreados.
    Recibe una lista de tuplas con la estructura de la tabla 'productos'.
    """
    # Encabezado de columnas
    encabezado = (
        f"{'ID':<5} {'Nombre':<20} {'Descripción':<25} "
        f"{'Cant':>6} {'Precio':>10} {'Categoría':<15}"
    )
    separador = "─" * len(encabezado)

    print(Fore.CYAN + separador)
    print(Fore.CYAN + Style.BRIGHT + encabezado)
    print(Fore.CYAN + separador)

    for f in filas:
        # Colorear filas con stock bajo (cantidad <= 5) en amarillo
        color = Fore.YELLOW if f[3] <= 5 else Fore.WHITE
        print(color + (
            f"{f[0]:<5} {f[1]:<20} {str(f[2] or ''):<25} "
            f"{f[3]:>6} {f[4]:>10.2f} {str(f[5] or ''):<15}"
        ))

    print(Fore.CYAN + separador)
    print(Fore.WHITE + f"  Total: {len(filas)} producto(s)")


# ─────────────────────────────────────────────
# MENÚ PRINCIPAL
# ─────────────────────────────────────────────

OPCIONES_MENU = [
    ("1", "Registrar nuevo producto"),
    ("2", "Ver todos los productos"),
    ("3", "Actualizar producto"),
    ("4", "Eliminar producto"),
    ("5", "Buscar producto"),
    ("6", "Reporte de stock bajo"),
    ("0", "Salir"),
]


def mostrar_menu():
    """Imprime el menú principal en la terminal."""
    print(Fore.BLUE + Style.BRIGHT + "\n╔══════════════════════════════════╗")
    print(Fore.BLUE + Style.BRIGHT +   "║   SISTEMA DE GESTIÓN DE INVENTARIO ║")
    print(Fore.BLUE + Style.BRIGHT +   "╚══════════════════════════════════╝")
    for clave, descripcion in OPCIONES_MENU:
        color = Fore.RED if clave == "0" else Fore.WHITE
        print(color + f"  [{clave}] {descripcion}")


def main():
    """Punto de entrada del programa. Inicializa la BD y lanza el bucle del menú."""
    crear_tabla()  # Asegurar que la tabla exista antes de operar

    acciones = {
        "1": registrar_producto,
        "2": ver_productos,
        "3": actualizar_producto,
        "4": eliminar_producto,
        "5": buscar_producto,
        "6": reporte_stock_bajo,
    }

    while True:
        mostrar_menu()
        opcion = input(Fore.WHITE + "\nElige una opción: ").strip()

        if opcion == "0":
            print(Fore.GREEN + "\n¡Hasta luego!\n")
            break
        elif opcion in acciones:
            acciones[opcion]()
        else:
            print(Fore.RED + "Opción no válida. Intenta de nuevo.")


# ─────────────────────────────────────────────
if __name__ == "__main__":
    main()
