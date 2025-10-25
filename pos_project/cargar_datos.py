import os
import django
import csv
import uuid

# --- NO TOCAR ESTA PARTE ---
# 1. Configura el entorno de Django para poder usar los modelos
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pos_project.settings')
django.setup()
# --- FIN DE LA CONFIGURACIÓN ---

# 2. Importa tus modelos (DEBES hacerlo después de django.setup())
from core.models import GrupoArticulo, LineaArticulo
from pos_project.choices import EstadoEntidades

def cargar_grupos():
    print("Iniciando carga de Grupos de Artículos...")
    # Opcional: Borra todos los grupos antiguos para evitar duplicados
    GrupoArticulo.objects.all().delete()
    
    try:
        with open('grupos_articulos.csv', mode='r', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file) # Lee el CSV como un diccionario
            
            for row in reader:
                # Crea el objeto GrupoArticulo en la base de datos
                GrupoArticulo.objects.create(
                    grupo_id=uuid.UUID(row['grupo_id']), # Convierte el texto a UUID
                    codigo_grupo=row['codigo_grupo'],
                    nombre_grupo=row['nombre_grupo'],
                    estado=int(row['estado']) # Convierte el texto a número
                )
        print(f"¡Carga de grupos exitosa! Total: {GrupoArticulo.objects.count()} grupos.")
    
    except FileNotFoundError:
        print("ERROR: No se encontró el archivo 'grupos_articulos.csv'. Asegúrate de que esté en la misma carpeta que manage.py")
    except Exception as e:
        print(f"Ocurrió un error al cargar grupos: {e}")

def cargar_lineas():
    print("\nIniciando carga de Líneas de Artículos...")
    # Opcional: Borra las líneas antiguas
    LineaArticulo.objects.all().delete()
    
    # Obtenemos los IDs de todos los grupos que SÍ existen en la BD
    grupos_en_db = set(GrupoArticulo.objects.values_list('grupo_id', flat=True))
    
    try:
        with open('catalogo_lineas_proyecto_uss.csv', mode='r', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)
            lineas_para_crear = []
            
            for row in reader:
                grupo_id_csv = uuid.UUID(row['grupo_id'])
                
                # Verificación: Solo cargamos la línea si su grupo_id existe en la BD
                if grupo_id_csv in grupos_en_db:
                    linea = LineaArticulo(
                        linea_id=uuid.UUID(row['linea_id']),
                        codigo_linea=row['codigo_linea'],
                        # ¡IMPORTANTE! Asignamos el ID directamente al campo _id
                        # Esto es muy eficiente para la base de datos
                        grupo_id=grupo_id_csv, 
                        nombre_linea=row['nombre_linea'],
                        estado=int(row['estado'])
                    )
                    lineas_para_crear.append(linea)
                else:
                    print(f"ADVERTENCIA: Saltando línea '{row['nombre_linea']}' porque su grupo_id '{row['grupo_id']}' no existe en la base de datos.")
            
            # Usamos bulk_create para insertar todas las líneas en una sola consulta
            # Es muchísimo más rápido que crear una por una
            LineaArticulo.objects.bulk_create(lineas_para_crear)
            print(f"¡Carga de líneas exitosa! Total: {LineaArticulo.objects.count()} líneas.")

    except FileNotFoundError:
        print("ERROR: No se encontró el archivo 'catalogo_lineas_proyecto_uss.csv'. Asegúrate de que esté en la misma carpeta que manage.py")
    except Exception as e:
        print(f"Ocurrió un error al cargar líneas: {e}")


# --- EJECUCIÓN DEL SCRIPT ---
if __name__ == "__main__":
    cargar_grupos() # ¡Siempre cargar grupos PRIMERO!
    cargar_lineas()
    print("\n--- Proceso de carga de datos finalizado. ---")