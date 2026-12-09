import random
import time
import mysql.connector
from faker import Faker

fake = Faker("es_ES")
Faker.seed(42)
random.seed(42)

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "ecoruta_user",
    "password": "ecoruta_pass",
    "database": "ecoruta_mysql"
}

DDL_TABLES = [
    """CREATE TABLE IF NOT EXISTS roles (
        id_rol INT PRIMARY KEY, nombre_rol VARCHAR(50) NOT NULL, descripcion VARCHAR(200)
    );""",
    """CREATE TABLE IF NOT EXISTS departamentos (
        id_departamento INT PRIMARY KEY, nombre VARCHAR(100) NOT NULL, edificio VARCHAR(50)
    );""",
    """CREATE TABLE IF NOT EXISTS usuarios (
        id_usuario INT PRIMARY KEY, id_rol INT, id_departamento INT,
        nombre VARCHAR(80) NOT NULL, apellidos VARCHAR(100) NOT NULL,
        email VARCHAR(120) UNIQUE NOT NULL, telefono VARCHAR(30),
        ecopuntos_saldo INT DEFAULT 0, fecha_registro DATE,
        FOREIGN KEY (id_rol) REFERENCES roles(id_rol),
        FOREIGN KEY (id_departamento) REFERENCES departamentos(id_departamento)
    );""",
    """CREATE TABLE IF NOT EXISTS zonas_origen (
        id_zona INT PRIMARY KEY, nombre_barrio VARCHAR(100) NOT NULL,
        codigo_postal VARCHAR(10), distancia_km DECIMAL(5,2)
    );""",
    """CREATE TABLE IF NOT EXISTS rutas (
        id_ruta INT PRIMARY KEY, id_conductor INT, id_zona_origen INT,
        fecha_hora_salida TIMESTAMP, tipo_movilidad VARCHAR(50),
        co2_ahorrado_kg DECIMAL(6,2), estado VARCHAR(30),
        FOREIGN KEY (id_conductor) REFERENCES usuarios(id_usuario),
        FOREIGN KEY (id_zona_origen) REFERENCES zonas_origen(id_zona)
    );"""
]

def conectar_con_reintento():
    for intento in range(10):
        try:
            return mysql.connector.connect(**DB_CONFIG)
        except mysql.connector.Error:
            print(f"Esperando a que MySQL esté listo... ({intento + 1}/10)")
            time.sleep(3)
    raise RuntimeError("No se pudo conectar con MySQL. Verifica que Docker esté arrancado.")

def inicializar_mysql():
    conn = conectar_con_reintento()
    cursor = conn.cursor()

    for ddl in DDL_TABLES:
        cursor.execute(ddl)

    roles = [
        (1, "Alumno", "Estudiante matriculado"),
        (2, "Docente", "Profesorado del instituto"),
        (3, "Personal PAS", "Administración y servicios"),
        (4, "Vecino Colaborador", "Residente del barrio")
    ]
    departamentos = [
        (1, "Informática", "Edificio A"),
        (2, "Ciencias", "Edificio B"),
        (3, "Tecnología", "Taller Norte")
    ]
    cursor.executemany("INSERT IGNORE INTO roles VALUES (%s, %s, %s)", roles)
    cursor.executemany("INSERT IGNORE INTO departamentos VALUES (%s, %s, %s)", departamentos)

    usuarios = []
    for i in range(1, 26):
        usuarios.append((
            i, random.choice([1, 1, 2, 3, 4]), random.randint(1, 3),
            fake.first_name(), fake.last_name(), fake.unique.email(),
            fake.phone_number(), random.randint(100, 1200),
            fake.date_between(start_date="-1y", end_date="today")
        ))
    cursor.executemany("INSERT IGNORE INTO usuarios VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)", usuarios)

    zonas = [(i, f"Barrio {fake.city()}", fake.postcode(), round(random.uniform(1.5, 14.0), 2)) for i in range(1, 6)]
    cursor.executemany("INSERT IGNORE INTO zonas_origen VALUES (%s,%s,%s,%s)", zonas)

    modos = ["Carpooling", "Bicicleta", "A pie en grupo", "Autobús Urbano"]
    rutas = []
    for i in range(1, 31):
        rutas.append((
            i, random.randint(1, 25), random.randint(1, 5),
            fake.date_time_this_year(), random.choice(modos),
            round(random.uniform(0.8, 4.5), 2), "Completada"
        ))
    cursor.executemany("INSERT IGNORE INTO rutas VALUES (%s,%s,%s,%s,%s,%s,%s)", rutas)

    conn.commit()
    cursor.close()
    conn.close()
    print("[OK] Base de datos MySQL 'ecoruta_mysql' creada y poblada correctamente.")

if __name__ == "__main__":
    inicializar_mysql()