import mysql.connector
import redis

MYSQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "ecoruta_user",
    "password": "ecoruta_pass",
    "database": "ecoruta_mysql"
}

def vaciar_redis():
    r = redis.Redis(host="127.0.0.1", port=6379, db=0, decode_responses=True)
    claves_antes = r.dbsize()
    r.flushall()
    claves_despues = r.dbsize()
    print(f"[OK] Redis vaciado por completo (claves eliminadas: {claves_antes} -> actuales: {claves_despues}).")

def vaciar_mysql():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor()
    cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
    tablas = ["rutas", "zonas_origen", "usuarios", "departamentos", "roles"]
    for tabla in tablas:
        cursor.execute(f"DROP TABLE IF EXISTS {tabla};")
    cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
    conn.commit()
    cursor.close()
    conn.close()
    print("[OK] Base de datos MySQL 'ecoruta_mysql' vaciada (todas las tablas eliminadas).")

if __name__ == "__main__":
    print("Iniciando limpieza total del entorno EcoRuta Campus...")
    vaciar_redis()
    vaciar_mysql()
    print("Entorno completamente limpio.")