"""
Script para sincronizar Data pesos.xlsx con la base de datos SQLite y subir a GitHub/Vercel.
"""
import os
import sys
import subprocess
import sqlite3

def main():
    print("=" * 60)
    print("   Sincronización de Control de Pesos a la Web")
    print("   Camposol S.A.")
    print("=" * 60)
    print()

    base_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(base_dir)

    excel_path = os.path.join(base_dir, "Data pesos.xlsx")
    db_path = os.path.join(base_dir, "data_pesos.db")

    if not os.path.exists(excel_path):
        print(f"[ERROR] No se encontró el archivo: {excel_path}")
        return 1

    # 1. Actualizar base de datos
    print("[1/3] Leyendo Excel 'Data pesos.xlsx' y actualizando base de datos...")
    try:
        import data_engine
        data_engine.sync_database_if_needed(force=True)
    except Exception as e:
        print(f"[ERROR] Falló el procesamiento del Excel: {e}")
        return 1

    # Verificar datos cargados
    try:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()
        total_muestreos, min_fecha, max_fecha, max_sem = cur.execute(
            "SELECT count(*), min(fecha), max(fecha), max(semana) FROM muestreos"
        ).fetchone()
        conn.close()
        print(f"      OK -> Muestreos totales: {total_muestreos:,} | Semana max: {max_sem} | Fecha: {max_fecha}")
    except Exception as e:
        print(f"      [Aviso] Base de datos creada pero no se pudo consultar el resumen: {e}")

    print()

    # 2. Guardar en Git local
    print("[2/3] Preparando cambios locales en Git...")
    try:
        subprocess.run(["git", "add", "data_pesos.db"], check=True)
        commit_res = subprocess.run(
            ["git", "commit", "-m", f"Actualizar base de datos desde Excel (hasta sem {max_sem if 'max_sem' in locals() else 'nueva'})"],
            capture_output=True,
            text=True
        )
        if commit_res.returncode == 0:
            print("      OK -> Cambios guardados localmente.")
        else:
            if "nothing to commit" in commit_res.stdout or "nothing to commit" in commit_res.stderr:
                print("      Aviso -> La base de datos no tiene cambios nuevos respecto a GitHub.")
            else:
                print(f"      Aviso commit: {commit_res.stdout.strip()}")
    except Exception as e:
        print(f"[ERROR] Falló el guardado local en Git: {e}")
        return 1

    print()

    # 3. Subir a GitHub
    print("[3/3] Subiendo cambios a GitHub (Vercel actualizará la app web)...")
    try:
        push_res = subprocess.run(["git", "push", "origin", "master"], check=True)
        print("      OK -> Subido exitosamente a GitHub.")
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Falló el push a GitHub. Verifica tu conexión a internet o permisos: {e}")
        return 1

    print()
    print("=" * 60)
    print("   ¡SINCRONIZACIÓN EXITOSA!")
    print("   La aplicación web estará actualizada en 1-2 minutos en Vercel.")
    print("=" * 60)
    print()
    return 0

if __name__ == "__main__":
    sys.exit(main())
