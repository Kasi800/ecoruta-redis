import redis
from redis.commands.json.path import Path
from redis.commands.search.field import TextField, NumericField, TagField
from redis.commands.search.index_definition import IndexDefinition, IndexType
from redis.commands.search.query import Query
import redis.commands.search.aggregation as aggregations
import redis.commands.search.reducers as reducers

# Conexión con decode_responses=True para manejar strings limpios
r = redis.Redis(host="127.0.0.1", port=6379, db=0, decode_responses=True)

def banner(num, titulo, explicacion):
    print("\n" + "=" * 80)
    print(f"EJERCICIO {num}: {titulo}")
    print(f"DESCRIPCIÓN: {explicacion}")
    print("-" * 80)

def ejecutar_ejercicios():
    # Limpieza previa del entorno para garantizar ejecución limpia e idempotente
    r.flushall()

    # -------------------------------------------------------------------------
    # 1. Crear registros clave-valor (0.25 pts)
    # -------------------------------------------------------------------------
    banner(
        1,
        "Crear registros clave-valor (SET)",
        "Registra saldos de ecopuntos de usuarios y lecturas rápidas de estado de aulas."
    )
    registros_iniciales = {
        "usuario:101:puntos": "150",
        "usuario:102:puntos": "320",
        "usuario:103:puntos": "150",
        "usuario:201:puntos": "500",
        "usuario:202:puntos": "80",
        "aula:A1:estado": "activa",
        "aula:A2:estado": "inactiva",
        "aula:B1:estado": "activa",
        "config:tarifa_co2": "25"
    }
    for clave, valor in registros_iniciales.items():
        r.set(clave, valor)
    print(f"EFECTO: Se han insertado {len(registros_iniciales)} pares clave-valor en Redis.")
    for k, v in registros_iniciales.items():
        print(f"  -> Guardado: {k} = {v}")

    # -------------------------------------------------------------------------
    # 2. Obtener y mostrar el número de claves registradas (0.25 pts)
    # -------------------------------------------------------------------------
    banner(
        2,
        "Obtener y mostrar el número de claves registradas (DBSIZE)",
        "Consulta el total de claves almacenadas actualmente en la base de datos Redis."
    )
    total_claves = r.dbsize()
    print(f"EFECTO: Actualmente existen {total_claves} claves registradas en Redis.")

    # -------------------------------------------------------------------------
    # 3. Obtener y mostrar un registro en base a una clave (0.25 pts)
    # -------------------------------------------------------------------------
    banner(
        3,
        "Obtener y mostrar un registro en base a una clave (GET)",
        "Recupera los ecopuntos acumulados por el usuario con ID 102."
    )
    clave_buscar = "usuario:102:puntos"
    valor_obtenido = r.get(clave_buscar)
    print(f"EFECTO: Consulta sobre '{clave_buscar}' -> Valor obtenido: '{valor_obtenido}' ecopuntos.")

    # -------------------------------------------------------------------------
    # 4. Actualizar el valor de una clave y mostrar el nuevo valor (0.25 pts)
    # -------------------------------------------------------------------------
    banner(
        4,
        "Actualizar el valor de una clave y mostrar el nuevo valor (SET / INCRBY)",
        "El usuario 102 completa una ruta en bicicleta (+50 ecopuntos). Actualizamos su saldo."
    )
    antes = r.get("usuario:102:puntos")
    nuevo_valor = r.incrby("usuario:102:puntos", 50)
    print(f"EFECTO: La clave 'usuario:102:puntos' pasó de '{antes}' a '{nuevo_valor}'.")

    # -------------------------------------------------------------------------
    # 5. Eliminar una clave-valor y mostrar la clave y el valor eliminado (0.25 pts)
    # -------------------------------------------------------------------------
    banner(
        5,
        "Eliminar una clave-valor y mostrar clave y valor eliminado (GETDEL)",
        "Elimina de forma atómica la clave temporal 'config:tarifa_co2' recuperando su contenido."
    )
    clave_eliminar = "config:tarifa_co2"
    valor_eliminado = r.getdel(clave_eliminar)
    print(f"EFECTO: Eliminada clave '{clave_eliminar}' cuyo valor era '{valor_eliminado}'.")
    print(f"  -> Claves restantes en BD: {r.dbsize()}")

    # -------------------------------------------------------------------------
    # 6. Obtener y mostrar todas las claves guardadas (0.25 pts)
    # -------------------------------------------------------------------------
    banner(
        6,
        "Obtener y mostrar todas las claves guardadas (KEYS '*')",
        "Lista la totalidad de identificadores de claves activas en memoria."
    )
    todas_claves = sorted(r.keys("*"))
    print(f"EFECTO: Se encontraron {len(todas_claves)} claves:")
    for c in todas_claves:
        print(f"  - {c}")

    # -------------------------------------------------------------------------
    # 7. Obtener y mostrar todos los valores guardados (0.25 pts)
    # -------------------------------------------------------------------------
    banner(
        7,
        "Obtener y mostrar todos los valores guardados (MGET)",
        "Recupera todos los valores correspondientes a las claves existentes."
    )
    todos_valores = r.mget(todas_claves)
    print("EFECTO: Valores almacenados actualmente:")
    for k, v in zip(todas_claves, todos_valores):
        print(f"  - [{k}] -> {v}")

    # -------------------------------------------------------------------------
    # 8. Obtener y mostrar varios registros con patrón usando * (0.5 pts)
    # -------------------------------------------------------------------------
    banner(
        8,
        "Buscar registros con patrón comodín '*' (KEYS 'usuario:*')",
        "Filtra todas las claves pertenecientes a cualquier usuario del instituto."
    )
    claves_usuarios = sorted(r.keys("usuario:*"))
    print("EFECTO: Coincidencias con 'usuario:*':")
    for k in claves_usuarios:
        print(f"  -> {k} = {r.get(k)}")

    # -------------------------------------------------------------------------
    # 9. Obtener y mostrar varios registros con patrón usando [] (0.5 pts)
    # -------------------------------------------------------------------------
    banner(
        9,
        "Buscar registros con patrón de rango/conjunto '[]' (KEYS 'usuario:10[13]:puntos')",
        "Selecciona específicamente los usuarios terminados en 1 o 3 de la serie 100."
    )
    claves_corchetes = sorted(r.keys("usuario:10[13]:puntos"))
    print("EFECTO: Coincidencias con 'usuario:10[13]:puntos':")
    for k in claves_corchetes:
        print(f"  -> {k} = {r.get(k)}")

    # -------------------------------------------------------------------------
    # 10. Obtener y mostrar varios registros con patrón usando ? (0.5 pts)
    # -------------------------------------------------------------------------
    banner(
        10,
        "Buscar registros con patrón de un carácter '?' (KEYS 'aula:A?:estado')",
        "Obtiene todas las aulas del bloque A con un único carácter tras la 'A'."
    )
    claves_interrogacion = sorted(r.keys("aula:A?:estado"))
    print("EFECTO: Coincidencias con 'aula:A?:estado':")
    for k in claves_interrogacion:
        print(f"  -> {k} = {r.get(k)}")

    # -------------------------------------------------------------------------
    # 11. Obtener y mostrar varios registros filtrados por un valor concreto (0.5 pts)
    # -------------------------------------------------------------------------
    banner(
        11,
        "Filtrar registros por un valor en concreto (valor == '150')",
        "Recorre los usuarios y muestra únicamente aquellos con exactamente 150 ecopuntos."
    )
    filtrados_150 = {k: r.get(k) for k in r.keys("usuario:*:puntos") if r.get(k) == "150"}
    print(f"EFECTO: Encontrados {len(filtrados_150)} registros con valor exacto '150':")
    for k, v in filtrados_150.items():
        print(f"  -> {k} = {v}")

    # -------------------------------------------------------------------------
    # 12. Actualizar una serie de registros en base a un filtro (0.5 pts)
    # -------------------------------------------------------------------------
    banner(
        12,
        "Actualizar registros según filtro (+1 punto a usuarios con >= 150 puntos)",
        "Aplica una bonificación de +1 ecopunto a los usuarios que tienen 150 o más puntos."
    )
    actualizados = 0
    for k in sorted(r.keys("usuario:*:puntos")):
        val_actual = int(r.get(k))
        if val_actual >= 150:
            nuevo = r.incr(k)  # Incrementa su valor en 1
            actualizados += 1
            print(f"  -> Actualizado {k}: {val_actual} -> {nuevo}")
    print(f"EFECTO: Se incrementó en +1 el saldo de {actualizados} usuarios.")

    # -------------------------------------------------------------------------
    # 13. Eliminar una serie de registros en base a un filtro (0.5 pts)
    # -------------------------------------------------------------------------
    banner(
        13,
        "Eliminar registros según filtro (usuarios con < 100 puntos)",
        "Purga las cuentas inactivas cuyo saldo de ecopuntos sea inferior a 100."
    )
    eliminados = []
    for k in sorted(r.keys("usuario:*:puntos")):
        val = int(r.get(k))
        if val < 100:
            r.delete(k)
            eliminados.append((k, val))
    print(f"EFECTO: Se eliminaron {len(eliminados)} registros con saldo < 100:")
    for k, v in eliminados:
        print(f"  -> Eliminado: {k} (tenía {v} puntos)")

    # -------------------------------------------------------------------------
    # 14. Crear una estructura en JSON de array de datos (0.5 pts)
    # -------------------------------------------------------------------------
    banner(
        14,
        "Crear estructura JSON de array de datos (JSON.SET)",
        "Almacena en 'ecoruta:catalogo_rutas' un array JSON con rutas sostenibles del centro."
    )
    rutas_json = [
        {"id": 1, "barrio": "Nervión", "modo": "Bicicleta", "distancia_km": 4.2, "co2_kg": 0.85},
        {"id": 2, "barrio": "Triana", "modo": "Carpooling", "distancia_km": 6.5, "co2_kg": 1.40},
        {"id": 3, "barrio": "Macarena", "modo": "Bicicleta", "distancia_km": 3.1, "co2_kg": 0.62},
        {"id": 4, "barrio": "Los Remedios", "modo": "Autobús", "distancia_km": 5.8, "co2_kg": 1.15}
    ]
    r.json().set("ecoruta:catalogo_rutas", Path.root_path(), rutas_json)
    guardado_json = r.json().get("ecoruta:catalogo_rutas")
    print(f"EFECTO: Array JSON creado con {len(guardado_json)} objetos en 'ecoruta:catalogo_rutas'.")

    # -------------------------------------------------------------------------
    # 15. Realizar un filtro por cada atributo de la estructura JSON (0.5 pts)
    # -------------------------------------------------------------------------
    banner(
        15,
        "Filtrar por CADA atributo de la estructura JSON (JSONPath)",
        "Ejecuta consultas JSONPath filtrando por id, barrio, modo, distancia_km y co2_kg."
    )
    f_id = r.json().get("ecoruta:catalogo_rutas", "$[?(@.id == 2)]")
    f_barrio = r.json().get("ecoruta:catalogo_rutas", "$[?(@.barrio == 'Nervión')]")
    f_modo = r.json().get("ecoruta:catalogo_rutas", "$[?(@.modo == 'Bicicleta')]")
    f_dist = r.json().get("ecoruta:catalogo_rutas", "$[?(@.distancia_km > 5.0)]")
    f_co2 = r.json().get("ecoruta:catalogo_rutas", "$[?(@.co2_kg >= 1.0)]")

    print(f"  1) Filtro por 'id == 2': {f_id}")
    print(f"  2) Filtro por 'barrio == Nervión': {f_barrio}")
    print(f"  3) Filtro por 'modo == Bicicleta': {f_modo}")
    print(f"  4) Filtro por 'distancia_km > 5.0': {f_dist}")
    print(f"  5) Filtro por 'co2_kg >= 1.0': {f_co2}")
    print("EFECTO: Todos los atributos del array JSON han sido consultados y filtrados.")

    # -------------------------------------------------------------------------
    # 16. Crear una lista en Redis (0.25 pts)
    # -------------------------------------------------------------------------
    banner(
        16,
        "Crear una lista en Redis (RPUSH)",
        "Crea una cola de alertas IoT de consumo energético en 'ecoruta:alertas_iot'."
    )
    clave_lista = "ecoruta:alertas_iot"
    r.delete(clave_lista)
    eventos_iot = [
        "CRITICO: Aula A1 consumo 12.4 kWh sin ocupación",
        "INFO: Aula B2 temperatura óptima 21.5C",
        "CRITICO: Taller Norte luces encendidas fuera de horario",
        "AVISO: Parking bicicletas al 90% de capacidad",
        "CRITICO: Laboratorio 3 climatización activa en fin de semana"
    ]
    longitud = r.rpush(clave_lista, *eventos_iot)
    print(f"EFECTO: Lista '{clave_lista}' creada con {longitud} elementos.")

    # -------------------------------------------------------------------------
    # 17. Obtener elementos de una lista con un filtro en concreto (0.5 pts)
    # -------------------------------------------------------------------------
    banner(
        17,
        "Obtener elementos de una lista con un filtro concreto (LRANGE + filtro 'CRITICO')",
        "Recupera todos los elementos de la lista y filtra solo las alertas de nivel CRITICO."
    )
    todos_elementos = r.lrange(clave_lista, 0, -1)
    criticos = [item for item in todos_elementos if "CRITICO" in item]
    print(f"EFECTO: De {len(todos_elementos)} eventos en la lista, {len(criticos)} son CRITICOS:")
    for item in criticos:
        print(f"  -> {item}")

    # -------------------------------------------------------------------------
    # 18. Crear datos con índices, definiendo esquema de >= 3 campos (0.5 pts)
    # -------------------------------------------------------------------------
    banner(
        18,
        "Crear datos con índices y esquema de 4 campos (FT.CREATE)",
        "Define el índice 'idx:usuarios' sobre hashes 'perfil_user:*' con 4 campos indexados."
    )
    schema = (
        TextField("nombre"),
        TagField("rol"),
        TagField("barrio"),
        NumericField("ecopuntos", sortable=True)
    )
    r.ft("idx:usuarios").create_index(
        schema,
        definition=IndexDefinition(prefix=["perfil_user:"], index_type=IndexType.HASH)
    )

    perfiles = {
        "perfil_user:1": {"nombre": "Laura Gómez", "rol": "Alumno", "barrio": "Nervion", "ecopuntos": 420},
        "perfil_user:2": {"nombre": "Carlos Ruiz", "rol": "Docente", "barrio": "Triana", "ecopuntos": 680},
        "perfil_user:3": {"nombre": "Elena Martín", "rol": "Alumno", "barrio": "Nervion", "ecopuntos": 310},
        "perfil_user:4": {"nombre": "Javier López", "rol": "Vecino", "barrio": "Triana", "ecopuntos": 510},
        "perfil_user:5": {"nombre": "Sofía Torres", "rol": "Docente", "barrio": "Macarena", "ecopuntos": 790}
    }
    for k, datos in perfiles.items():
        r.hset(k, mapping=datos)

    info_idx = r.ft("idx:usuarios").info()
    print(f"EFECTO: Índice 'idx:usuarios' creado con 4 campos (nombre, rol, barrio, ecopuntos).")
    print(f"  -> Documentos indexados automáticamente: {info_idx['num_docs']}")

    # -------------------------------------------------------------------------
    # 19. Realizar una búsqueda con índices en base a un campo (0.5 pts)
    # -------------------------------------------------------------------------
    banner(
        19,
        "Búsqueda con índices en base a un campo (FT.SEARCH @rol:{Docente})",
        "Consulta el índice secundario para obtener todos los usuarios cuyo rol es 'Docente'."
    )
    query_docentes = Query("@rol:{Docente}").sort_by("ecopuntos", asc=False)
    res_busqueda = r.ft("idx:usuarios").search(query_docentes)
    print(f"EFECTO: La búsqueda indexada devolvió {res_busqueda.total} resultados:")
    for doc in res_busqueda.docs:
        print(f"  -> ID: {doc.id} | Nombre: {doc.nombre} | Barrio: {doc.barrio} | Ecopuntos: {doc.ecopuntos}")

    # -------------------------------------------------------------------------
    # 20. Realizar un GROUP BY usando los índices (0.5 pts)
    # -------------------------------------------------------------------------
    banner(
        20,
        "Realizar un GROUP BY usando los índices (FT.AGGREGATE)",
        "Agrupa los usuarios indexados por '@rol' calculando total de usuarios y suma de ecopuntos."
    )
    req_agg = (
        aggregations.AggregateRequest("*")
        .group_by(["@rol"], reducers.count().alias("total_usuarios"), reducers.sum("@ecopuntos").alias("suma_ecopuntos"))
        .sort_by(aggregations.Desc("@suma_ecopuntos"))
    )
    res_agg = r.ft("idx:usuarios").aggregate(req_agg)
    print("EFECTO: Agregación GROUP BY por rol ejecutada sobre el índice:")
    for fila in res_agg.rows:
        # fila viene como lista ['rol', 'Docente', 'total_usuarios', '2', 'suma_ecopuntos', '1470']
        datos_fila = dict(zip(fila[::2], fila[1::2]))
        print(f"  -> Rol: {datos_fila['rol']:10s} | Usuarios: {datos_fila['total_usuarios']} | Total Ecopuntos: {datos_fila['suma_ecopuntos']}")

    print("\n" + "=" * 80)
    print("TODOS LOS EJERCICIOS (1 AL 20) SE HAN EJECUTADO CORRECTAMENTE SIN ERRORES.")
    print("=" * 80)

if __name__ == "__main__":
    ejecutar_ejercicios()