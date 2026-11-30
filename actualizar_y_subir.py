"""
Script interactivo para sincronizar Data pesos.xlsx con la base de datos SQLite y publicar en GitHub/Vercel.
Diseñado para mostrar el progreso en tiempo real al usuario y una confirmación final.
"""
import os
import sys
import time
import subprocess
import sqlite3

# Forzar salida en tiempo real en la consola de Windows
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(line_buffering=True, encoding='utf-8')
    except Exception:
        pass

def mostrar_notificacion_windows(titulo, mensaje):
    """Muestra una ventana emergente de Windows informando el resultado."""
    try:
        import ctypes
        # 0x40 = MB_ICONINFORMATION | 0x00 = MB_OK
        # Timeout de 20 segundos para que no se quede bloqueado si el usuario se retira
        if hasattr(ctypes.windll.user32, 'MessageBoxTimeoutW'):
            ctypes.windll.user32.MessageBoxTimeoutW(0, mensaje, titulo, 0x40, 0, 20000)
        else:
            ctypes.windll.user32.MessageBoxW(0, mensaje, titulo, 0x40)
    except Exception:
        pass

def main():
    inicio = time.time()

    print("=" * 68)
    print("      CAMPOSOL S.A. - ACTUALIZACIÓN DE CONTROL DE PESOS")
    print("=" * 68)
    print("  Este proceso lee el archivo 'Data pesos.xlsx', actualiza la")
    print("  base de datos local y sincroniza la plataforma web en Vercel.")
    print("=" * 68)
    print()

    base_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(base_dir)

    excel_path = os.path.join(base_dir, "Data pesos.xlsx")
    db_path = os.path.join(base_dir, "data_pesos.db")

    if not os.path.exists(excel_path):
        print(f"[ERROR CRÍTICO] No se encontró el archivo: {excel_path}")
        print("Asegúrate de que 'Data pesos.xlsx' esté en la misma carpeta.")
        return 1

    # PASO 1: Procesar Excel
    print("PASO 1/3: Procesando archivo Excel 'Data pesos.xlsx'...")
    print("-" * 68)
    try:
        import data_engine
        data_engine.sync_database_if_needed(force=True)
    except Exception as e:
        print(f"\n[ERROR] Ocurrió una falla al procesar el Excel: {e}")
        mostrar_notificacion_windows(
            "Error en Control de Pesos",
            f"Ocurrió un error al leer el Excel:\n{e}"
        )
        return 1

    print()

    # PASO 2: Verificar estadísticas
    print("PASO 2/3: Verificando datos consolidados...")
    print("-" * 68)
    total_muestreos = 0
    max_sem = 0
    max_fecha = ""
    try:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        total_muestreos, min_fecha, max_fecha, max_sem = cur.execute(
            "SELECT count(*), min(fecha), max(fecha), max(semana) FROM muestreos"
        ).fetchone()
        prod_count = cur.execute("SELECT count(*) FROM produccion").fetchone()[0]
        users_count = cur.execute("SELECT count(*) FROM usuarios").fetchone()[0]
        conn.close()

        print(f"   • Total de muestreos registrados : {total_muestreos:,}")
        print(f"   • Última semana incorporada     : Semana {max_sem}")
        print(f"   • Rango de fechas               : {min_fecha}  hasta  {max_fecha}")
        print(f"   • Registros de producción       : {prod_count:,}")
        print(f"   • Usuarios del sistema          : {users_count}")
    except Exception as e:
        print(f"   [Aviso] Base de datos actualizada, pero hubo un detalle al leer el resumen: {e}")

    print()

    # PASO 3: Git & GitHub
    print("PASO 3/3: Publicando cambios a GitHub y Vercel...")
    print("-" * 68)
    try:
        print("   -> Registrando base de datos en Git...", flush=True)
        subprocess.run(["git", "add", "data_pesos.db"], check=True)

        commit_msg = f"Actualizar base de datos con corte hasta sem {max_sem} ({max_fecha})"
        commit_res = subprocess.run(
            ["git", "commit", "-m", commit_msg],
            capture_output=True,
            text=True
        )

        if commit_res.returncode == 0:
            print("   -> Versión guardada localmente con éxito.")
        else:
            if "nothing to commit" in commit_res.stdout or "nothing to commit" in commit_res.stderr:
                print("   -> La base de datos ya está al día (no hubo registros nuevos).")
            else:
                print(f"   -> Nota de Git: {commit_res.stdout.strip()}")

        print("   -> Subiendo cambios al servidor remoto (origin/master)...", flush=True)
        push_res = subprocess.run(["git", "push", "origin", "master"], check=True)
        print("   -> [OK] Cambios subidos a GitHub exitosamente.")

    except subprocess.CalledProcessError as e:
        print(f"\n[ERROR] No se pudo subir a GitHub: {e}")
        print("Verifica tu conexión a internet o los permisos de red.")
        mostrar_notificacion_windows(
            "Error de Sincronización",
            "La base de datos se actualizó localmente, pero falló la conexión con GitHub."
        )
        return 1

    duracion = round(time.time() - inicio, 1)

    print()
    print("=" * 68)
    print("              ¡ACTUALIZACIÓN COMPLETADA CON ÉXITO!")
    print("=" * 68)
    print(f"  • Muestreos totales en el sistema : {total_muestreos:,}")
    print(f"  • Corte actualizado hasta        : Semana {max_sem} ({max_fecha})")
    print(f"  • Tiempo transcurrido             : {duracion} segundos")
    print()
    print("  La aplicación web se desplegará automáticamente en Vercel en")
    print("  aproximadamente 1 a 2 minutos.")
    print("=" * 68)
    print()

    # Mostrar notificación emergente de Windows
    mostrar_notificacion_windows(
        "Control de Pesos - Actualización Exitosa",
        f"¡La base de datos se actualizó y subió a GitHub con éxito!\n\n"
        f"• Muestreos totales: {total_muestreos:,}\n"
        f"• Última semana: {max_sem} ({max_fecha})\n"
        f"• Tiempo: {duracion}s\n\n"
        f"Vercel ya está desplegando la nueva versión en la web."
    )

    return 0

if __name__ == "__main__":
    sys.exit(main())
