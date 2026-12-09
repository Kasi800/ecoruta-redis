import datetime
import mysql.connector
import redis

MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "ecoruta_user",
    "password": "ecoruta_pass",
    "database": "ecoruta_mysql"
}

r = redis.Redis(host="127.0.0.1", port=6379, db=0, decode_responses=True)

def ejercicio_21_mysql_a_redis():
    print("\n" + "=" * 80)
    print("EJERCICIO 21: EXTRAER DATOS DE MYSQL MEDIANTE SQL E INCLUIRLOS EN REDIS")
    print("=" * 80)

    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor(dictionary=True)

    sql = """
        SELECT 
            u.id_usuario,
            CONCAT(u.nombre, ' ', u.apellidos) AS nombre_completo,
            r.nombre_rol AS rol,
            u.ecopuntos_saldo,
            COUNT(rt.id_ruta) AS viajes_realizados,
            ROUND(COALESCE(SUM(rt.co2_ahorrado_kg), 0), 2) AS total_co2_kg
        FROM usuarios u
        INNER JOIN roles r ON u.id_rol = r.id_rol
        LEFT JOIN rutas rt ON u.id_usuario = rt.id_conductor
        GROUP BY u.id_usuario, nombre_completo, r.nombre_rol, u.ecopuntos_saldo
        ORDER BY total_co2_kg DESC
        LIMIT 10;
    """
    cursor.execute(sql)
    filas = cursor.fetchall()
    cursor.close()
    conn.close()

    print(f"1. Consulta SQL ejecutada en MySQL: {len(filas)} registros extraídos.")
    for fila in filas:
        clave_redis = f"mysql_sync:top_conductor:{fila['id_usuario']}"
        r.hset(clave_redis, mapping={
            "nombre": fila["nombre_completo"],
            "rol": fila["rol"],
            "ecopuntos": int(fila["ecopuntos_saldo"]),
            "viajes": int(fila["viajes_realizados"]),
            "co2_ahorrado_kg": float(fila["total_co2_kg"])
        })
        print(f"  -> Insertado en Redis [{clave_redis}]: {fila['nombre_completo']} ({fila['total_co2_kg']} kg CO2)")

    print("EFECTO: Los datos relacionales de MySQL están ahora disponibles en caché de Redis.")

def ejercicio_22_redis_a_mysql():
    print("\n" + "=" * 80)
    print("EJERCICIO 22: OBTENER DATOS DE REDIS E INCLUIRLOS EN MYSQL")
    print("=" * 80)

    # Creamos 3 nuevas rutas registradas en tiempo real en Redis (simulando la app móvil)
    nuevas_rutas_redis = {
        "redis_ruta:901": {
            "id_conductor": "1",
            "id_zona_origen": "2",
            "tipo_movilidad": "Bicicleta Eléctrica",
            "co2_ahorrado_kg": "2.35",
            "estado": "Completada"
        },
        "redis_ruta:902": {
            "id_conductor": "3",
            "id_zona_origen": "1",
            "tipo_movilidad": "Carpooling",
            "co2_ahorrado_kg": "3.80",
            "estado": "Completada"
        },
        "redis_ruta:903": {
            "id_conductor": "5",
            "id_zona_origen": "4",
            "tipo_movilidad": "A pie en grupo",
            "co2_ahorrado_kg": "1.90",
            "estado": "Completada"
        }
    }
    for k, datos in nuevas_rutas_redis.items():
        r.hset(k, mapping=datos)

    # Leemos los registros desde Redis
    claves_redis = sorted(r.keys("redis_ruta:*"))
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor()

    cursor.execute("SELECT COALESCE(MAX(id_ruta), 0) FROM rutas;")
    siguiente_id = cursor.fetchone()[0] + 1

    insertados = 0
    for k in claves_redis:
        datos = r.hgetall(k)
        sql_insert = """
            INSERT INTO rutas (id_ruta, id_conductor, id_zona_origen, fecha_hora_salida, tipo_movilidad, co2_ahorrado_kg, estado)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        valores = (
            siguiente_id,
            int(datos["id_conductor"]),
            int(datos["id_zona_origen"]),
            datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            datos["tipo_movilidad"],
            float(datos["co2_ahorrado_kg"]),
            datos["estado"]
        )
        cursor.execute(sql_insert, valores)
        print(f"  -> Leído de Redis [{k}] e insertado en MySQL (rutas.id_ruta={siguiente_id}): {datos['tipo_movilidad']} ({datos['co2_ahorrado_kg']} kg CO2)")
        siguiente_id += 1
        insertados += 1

    conn.commit()
    cursor.close()
    conn.close()
    print(f"EFECTO: Se han consolidado {insertados} nuevos registros desde Redis hacia MySQL.")

if __name__ == "__main__":
    ejercicio_21_mysql_a_redis()
    ejercicio_22_redis_a_mysql()