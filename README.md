# 🌱 EcoRuta Campus — Integración Big Data con Redis Stack y MySQL

## 📋 Descripción del Proyecto

**EcoRuta Campus** es una plataforma inteligente de movilidad sostenible y eficiencia energética diseñada para la comunidad educativa y su entorno urbano. Este repositorio implementa la capa de procesamiento en memoria de alta velocidad utilizando **Redis Stack** (Clave-Valor, Listas, **RedisJSON** y **RediSearch** con índices secundarios y agregaciones) junto con la persistencia relacional en **MySQL 8.0**, todo desplegado mediante **Docker** para garantizar portabilidad total en cualquier equipo.

---

## 📁 Estructura del Repositorio

```text
ecoruta-redis/
├── docker/
│   ├── mysql/
│   │   └── Dockerfile              # Imagen personalizada de MySQL 8.0
│   └── redis/
│       └── Dockerfile              # Imagen de Redis Stack (JSON + RediSearch)
├── docker-compose.yml              # Orquestación de contenedores y volúmenes persistentes
├── requirements.txt                # Dependencias de Python (redis, mysql-connector, Faker)
├── 00_setup_mysql.py               # Crea las tablas en MySQL y las puebla con Faker
├── 01_redis_operaciones_1_20.py    # Ejecuta y detalla paso a paso los ejercicios 1 al 20
├── 02_sincronizacion_21_22.py      # Sincronización bidireccional MySQL <-> Redis (Ej. 21 y 22)
├── 03_vaciar_todo.py               # Limpia Redis (FLUSHALL) y elimina las tablas de MySQL
└── README.md                       # Documentación del proyecto
```

---

## 🚀 Requisitos Previos

* **Docker** y **Docker Compose** instalados y en ejecución.
* **Python 3.9 o superior**.

---

## 🛠️ Guía de Despliegue y Ejecución (Paso a Paso)

### 1. Levantar los contenedores Docker
Desde la raíz del repositorio, construye e inicia los servicios de **MySQL** y **Redis Stack**:

```bash
docker-compose up -d --build
```

| Servicio | Contenedor | Puerto Local | Credenciales / Detalles |
| :--- | :--- | :---: | :--- |
| **Redis Stack** | `ecoruta_redis` | `6379` | Incluye módulos `ReJSON` y `RediSearch` sin contraseña por defecto |
| **MySQL 8.0** | `ecoruta_mysql` | `3306` | BD: `ecoruta_mysql` \| User: `ecoruta_user` \| Pass: `ecoruta_pass` |

### 2. Instalar dependencias de Python
Instala los conectores oficiales y `Faker`:

```bash
pip install -r requirements.txt
```

### 3. Crear y poblar la base de datos relacional (MySQL)
Ejecuta el script inicial para construir el esquema de **EcoRuta Campus** en MySQL e insertar registros sintéticos de prueba:

```bash
python 00_setup_mysql.py
```

### 4. Ejecutar las 20 funcionalidades de Redis (`01_redis_operaciones_1_20.py`)
Lanza el script principal que ejecuta y explica en consola el efecto de cada operación sobre Redis:

```bash
python 01_redis_operaciones_1_20.py
```

**Funcionalidades incluidas:**
* **Operaciones Clave-Valor (1–7):** Creación (`SET`), conteo (`DBSIZE`), lectura (`GET`), actualización (`INCRBY`), eliminación atómica (`GETDEL`), listado de claves (`KEYS`) y valores (`MGET`).
* **Búsquedas por Patrones y Filtros (8–13):** Comodines `*`, conjuntos `[]`, carácter único `?`, filtrado por valor exacto, actualización masiva condicional (`+1`) y purga por filtro.
* **RedisJSON (14–15):** Almacenamiento de arrays de objetos JSON (`JSON.SET`) y consultas `JSONPath` filtrando por cada atributo (`id`, `barrio`, `modo`, `distancia_km`, `co2_kg`).
* **Listas en Redis (16–17):** Cola de alertas IoT (`RPUSH`) y extracción filtrada (`LRANGE`).
* **Índices Secundarios y Agregaciones (18–20):** Creación de esquema de 4 campos (`FT.CREATE`), búsquedas indexadas (`FT.SEARCH`) y agrupación analítica `GROUP BY` (`FT.AGGREGATE`).

### 5. Ejecutar la sincronización bidireccional SQL $\leftrightarrow$ Redis (`02_sincronizacion_21_22.py`)
Prueba la integración entre ambos motores de bases de datos:

```bash
python 02_sincronizacion_21_22.py
```

* **Ejercicio 21 (MySQL $\rightarrow$ Redis):** Ejecuta una consulta `JOIN` en MySQL para calcular el ranking de conductores con mayor ahorro de $CO_2$ y los almacena como Hashes en Redis.
* **Ejercicio 22 (Redis $\rightarrow$ MySQL):** Lee nuevas rutas sostenibles registradas en tiempo real en Redis y las consolida en la tabla `rutas` de MySQL.

### 6. Vaciar y limpiar todo el entorno (`03_vaciar_todo.py`)
Para reiniciar las pruebas desde cero eliminando todas las claves de Redis y borrando las tablas de MySQL:

```bash
python 03_vaciar_todo.py
```