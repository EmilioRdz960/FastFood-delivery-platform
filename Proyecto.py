import pandas as pd
import sqlalchemy
import pymysql
from os import system

autentificacion_exitosa = True
bucle_Principal = 1
username = ""

"""
    Esta funcion se encarga de realizar el login a la base de datos, solicitando al usuario su nombre de usuario y contraseña.
    El usuario tiene 3 intentos para ingresar sus credenciales correctamente. Si la autenticación es exitosa, se establece 
    una conexión a la base de datos y se retorna True junto con el nombre de usuario y el motor de conexión. 
    Si el usuario falla en los 3 intentos, se muestra un mensaje de error y el programa se cierra.
        Parametros de entrada: Ninguno
        Retorno: Tupla (autentificacion_exitosa[bool], username[str], engine[sqlalchemy.engine.Engine])
"""
def Autentificacion():
    inicio = 0

    while inicio != 3:
        try:
            # Solicitar al usuario que ingrese su nombre de usuario y contraseña
            username = input("Ingrese su nombre de usuario: ")
            password = input("Ingrese su contraseña: ")

            # Crear la cadena de conexión utilizando SQLAlchemy
            connection_string = f"mysql+pymysql://{username}:{password}@localhost:3306/proyecto_bd"

            # Crear el motor de conexión
            engine = sqlalchemy.create_engine(connection_string)

            # Probar la conexión
            with engine.connect() as connection:
                print("Conexión exitosa a la base de datos.")
                return username, engine  # Retornar True si la autenticación es exitosa
                break  # Salir del bucle si la conexión es exitosa

        # En caso de error en la conexión, mostrar un mensaje de error y permitir al usuario intentar nuevamente
        except Exception as e:
            print(f"Error al conectar a la base de datos: {e}")
            inicio += 1
            input("Presiona Enter para intentar nuevamente...")  # Pausa para que el usuario pueda leer el mensaje de error
            limpiar_pantalla()  # Limpiar la pantalla antes del siguiente intento
            if inicio == 3:
                limpiar_pantalla()
                print("Has alcanzado el número máximo de intentos. Por favor, inténtalo de nuevo más tarde.")
                exit()  # Salir del programa después de 3 intentos fallidos


"""
    Esta función muestra un menú de opciones para el usuario "Clientes". El usuario puede seleccionar entre consultar estado 
    del pedido, insertar registros de los clientes o realizar modificaciones a los registros existentes.
        Parametros de entrada: Ninguno
        Retorno: Opción seleccionada por el usuario (int).
"""
def Opciones_Clientes():
    print("Menú de opciones:")
    print("1. Alta de clientes")
    print("2. Realizar pedido")
    print("3. Modificación de datos personales")
    print("4. Consultar estado del pedido")
    print("5. Salir")
    opcion = int(input("Ingresa tu opción: "))
    return opcion

"""
    Esta funcion se encarga de interactuar con las opciones existentes para el usuario "Clientes". 
    Dependiendo de la opción seleccionada, se realizarán diferentes acciones, como mostrar los datos de los clientes o 
    permitir la modificación de registros. El usuario puede salir del menú seleccionando la opción 4. En caso de seleccionar
    una opcion no válida, se mostrará un mensaje de error y se le pedirá al usuario que ingrese una opción válida.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: Ninguno
"""
def Menu_Clientes(conexion):
    bucle_2 = 1
    while bucle_2 != 0:
        opcion = Opciones_Clientes()
        limpiar_pantalla()
        match opcion:
            case 1: # Opcion de insercion de datos
                iteracion = 1
                while iteracion != 0:
                    try:
                        Nombre, Apellido, Direccion, Telefono, Email, Contrasena, Tarjeta_Credito = Verificar_Datos_Cliente()
                        with conexion.begin() as connection:
                            sentencia = sqlalchemy.text("INSERT INTO datos_cliente (Nombre, Apellido_Patern, Direccion, Telefono, Email, Contrasena, No_TarjetaCred) VALUES (:Nombre, :Apellido_Patern, :Direccion, :Telefono, :Email, :Contrasena, :No_TarjetaCred)")
                            connection.execute(sentencia, {"Nombre": Nombre, "Apellido_Patern": Apellido, "Direccion": Direccion, "Telefono": Telefono, "Email": Email, "Contrasena": Contrasena, "No_TarjetaCred": Tarjeta_Credito})
                            print("Registro insertado exitosamente.")
                            connection.commit()  # Confirmar los cambios en la base de datos
                    except Exception as e:
                        print(f"Error al insertar el registro: {e}")
                        connection.rollback()  # Revertir los cambios en caso de error

                    if input("¿Deseas registrar otro cliente? (s/n): ").lower() == 's':
                        iteracion = 1
                    else:
                        iteracion = 0
                        print("Regresando al menú principal.")
                    limpiar_pantalla()

            case 2: # Caso 2, realizar un pedido
                print("Has seleccionado la opción 2: Realizar pedido.")
                id_platillo, cantidad_platillo, id_cliente = Consultar_Platillos(conexion)
                registrar_pedido(conexion, id_platillo, cantidad_platillo, id_cliente)

            case 3: # Caso 3, modificar datos personales
                print("Has seleccionado la opción 3: Modificación de datos personales.")
                Validacion_ID = 1
                while Validacion_ID != 0:
                    try:
                        id_cliente = int(input("Ingrese el su ID de cliente para modificar sus datos: "))
                        Validacion_ID = 0
                    except ValueError:
                        print("El valor ingresado no es un número entero válido. Por favor, ingrese un número entero.")
                try:
                    Nombre, Apellido, Direccion, Telefono, Email, Contrasena, Tarjeta_Credito = Verificar_Datos_Cliente()
                    with conexion.begin() as connection:
                        actualizacion = sqlalchemy.text("CALL actualizar_cliente(:ID_Cliente, :Nombre, :Apellido_Patern, :Direccion, :Telefono, :Email, :Contrasena, :No_TarjetaCred)")
                        connection.execute(actualizacion, {"ID_Cliente": id_cliente, "Nombre": Nombre, "Apellido_Patern": Apellido, "Direccion": Direccion, "Telefono": Telefono, "Email": Email, "Contrasena": Contrasena, "No_TarjetaCred": Tarjeta_Credito})
                        print("Registro modificado exitosamente.")
                        connection.commit()  # Confirmar los cambios en la base de datos
                except Exception as e:
                    print(f"Error al modificar el registro: {e}, regresando al menú principal.")
                    connection.rollback()  # Revertir los cambios en caso de error

            case 4: # Caso 4, consultar estado del pedido
                print("Has seleccionado la opción 4: Consultar estado del pedido.")
                Consultar_Estado_Pedido(conexion)

            case 5:
                print("Saliendo del programa. ¡Hasta luego!")
                conexion.dispose()  # Cerrar la conexión a la base de datos
                bucle_2 = 0
            case _:
                print("Opción no válida. Por favor, selecciona una opción válida")

"""
    Esta función se encarga de limpiar la pantalla de la consola. Es útil para mejorar la legibilidad de la información mostrada al usuario.
        Parametros de entrada: Ninguno
        Retorno: Ninguno
"""
def limpiar_pantalla():
    system('cls')


"""
    Esta función solicita al usuario que ingrese los datos necesarios para registrar un nuevo cliente en la base de datos.
    Los datos solicitados incluyen el nombre, apellido, dirección, teléfono, correo electrónico y número de tarjeta de crédito del cliente.
        Argumentos de entrada: Ninguno
        Retorno: Tupla con los datos del cliente (Nombre, Apellido, Direccion, Telefono, Email, Contrasena, Tarjeta_Credito).
"""
def Verificar_Datos_Cliente():
    Nombre = solicitar_no_vacio("Ingrese su nombre: ")
    Apellido = solicitar_no_vacio("Ingrese su apellido: ")
    Direccion = solicitar_no_vacio("Ingrese su dirección: ")
    Telefono = solicitar_no_vacio("Ingrese su teléfono: ")
    Email = solicitar_no_vacio("Ingrese su correo electrónico: ")
    Contrasena = solicitar_no_vacio("Ingrese su contraseña: ")
    Tarjeta_Credito = solicitar_no_vacio("Ingrese el número de tarjeta de crédito: ")
    return Nombre, Apellido, Direccion, Telefono, Email, Contrasena, Tarjeta_Credito


    """
        Esta función solicita al usuario que ingrese un valor no vacío. Si el usuario ingresa un valor vacío, se muestra un mensaje de error y se le pide que ingrese un valor nuevamente hasta que ingrese un valor válido.
        Parametros de entrada: mensaje (str) - El mensaje que se mostrará al usuario
        Retorno: valor (str) - El valor ingresado por el usuario que no está vacío.
    """
def solicitar_no_vacio(mensaje):
    valor = input(mensaje).strip()
    while valor == "":
        print("Este campo no puede estar vacío.")
        valor = input(mensaje).strip()
        return valor

"""
    Esta funcion se encarga de consultar los registros de la tabla platillos para posteriormente mostrarlos en la terminal y dar al usuario
    la opcion de elegir el platillo que desea pedir.
        Argumento de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: Nombre del platillo seleccionado por el usuario (str), lista con el nombre de los platillos disponibles (list).
"""
def Consultar_Platillos(conexion):
    opcion = 1
    opcion_cliente = 1
    with conexion.connect() as connection:
        consulta = sqlalchemy.text("SELECT * FROM catalogo_platillos")
        resultado = pd.read_sql_query(consulta, connection)
        Consulta_Cliente = sqlalchemy.text("SELECT * FROM datos_cliente")
        resultado_cliente = pd.read_sql_query(Consulta_Cliente, connection)
        lista_Clientes = resultado_cliente['ID_Cliente'].tolist() # Convertir la columna 'ID_Cliente' del DataFrame resultado_cliente en una lista de Python.
        lista_platillos = resultado['id_platillo'].tolist() # Convertir la columna 'Nombre_Platillo' del DataFrame resultado en una lista de Python.
    while opcion_cliente != 0: # Permite al usuario ingresar su ID de cliente y valida que el ID ingresado exista en la base de datos
        id_cliente = int(input("Ingrese su ID de cliente para realizar el pedido: "))
        if id_cliente in lista_Clientes:
            print(f"ID de cliente {id_cliente} válido. Continuando con el proceso de pedido.")
            opcion_cliente = 0
            input("Presione ENTER para continuar...")
        else:
            print("El ID de cliente ingresado no es válido. Por favor, ingrese un ID válido.")
    limpiar_pantalla()

    while opcion != 0: # Permite al usuario seleccional un platillo por medio de su id y la cantidad, al igualq ue valida que el platillo seleccionado exista en la base de datos
        print(resultado)
        eleccion = int(input("Ingrese el id del platillo que desea pedir: "))
        cantidad = int(input("Ingrese la cantidad que desea pedir: "))
        if eleccion in lista_platillos:
            print(f"Has seleccionado el platillo con id {eleccion} y una cantidad de {cantidad}.")
            opcion = 0
        else:
            print("El id del platillo ingresado no es válido. Por favor, ingrese un id válido.")
            input("Presiona Enter para intentar nuevamente...")  # Pausa para que el usuario pueda leer el mensaje de error
            limpiar_pantalla()
    return eleccion, cantidad, id_cliente


"""
    Esta función se encarga de registrar un nuevo pedido en la base de datos. Recibe como parámetros el motor de conexión, el ID del platillo seleccionado, la cantidad del platillo y el ID del cliente que realiza el pedido. La función llama a dos procedimientos almacenados: "sp_iniciar_registro_pedido" para iniciar el registro del pedido y obtener un ID de pedido temporal, y "sp_registrar_detalle_item" para registrar los detalles del pedido utilizando el ID temporal obtenido. Si el registro es exitoso, se muestra un mensaje de confirmación. En caso de error, se muestra un mensaje de error y se revierte cualquier cambio realizado en la base de datos.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos, id_platillo (int) - ID del platillo seleccionado, cantidad_platillo (int) - Cantidad del platillo seleccionada, id_cliente (int) - ID del cliente que realiza el pedido.
        Retorno: Ninguno
"""
def registrar_pedido(conexion, id_platillo, cantidad_platillo, id_cliente):
    with conexion.begin() as connection:
        try:
            sentencia_1 = sqlalchemy.text("CALL sp_iniciar_registro_pedido(:id_cliente, @id);")
            connection.execute(sentencia_1, {"id_cliente": id_cliente})
            sentencia_2 = sqlalchemy.text("CALL sp_registrar_detalle_item(@id, :id_platillo, :cantidad); ")
            connection.execute(sentencia_2, {"id_platillo": id_platillo, "cantidad": cantidad_platillo})
            print("Pedido registrado exitosamente.")
            connection.commit()  # Confirmar los cambios en la base de datos
        except Exception as e:
            print(f"Error al registrar el pedido: {e}/n Regresando al menú principal.")
            connection.rollback()  # Revertir los cambios en caso de error

"""
    Esta función se encarga de consultar el estado de un pedido específico. El usuario ingresa el ID del pedido que desea consultar, y la función valida que el ID ingresado exista en la base de datos. Si el ID es válido, se llama al procedimiento almacenado "sp_seguimiento_pedido" para obtener la información del pedido y mostrarla en la terminal. Si el ID no es válido, se muestra un mensaje de error y se regresa al menú principal.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: Ninguno
"""
def Consultar_Estado_Pedido(conexion):
    bucle = 1
    lista_id_pedidos = Consultar_ids_pedidos(conexion) # Obtener la lista de ID de pedidos existentes en la base de datos para validar la entrada del usuario
    with conexion.connect() as connection:        
        while bucle != 0:
            id_pedido = int(input("Ingrese el ID del pedido que desea consultar: "))
            if id_pedido in lista_id_pedidos:
                consulta = sqlalchemy.text("CALL sp_seguimiento_pedido(:id_pedido);")
                resultado = pd.read_sql_query(consulta, connection, params={"id_pedido": id_pedido})
                print(resultado)
                bucle = 0
                input("Presiona Enter para regresar al menú principal...")  # Pausa para que el usuario pueda leer la información del pedido
                limpiar_pantalla()
            else:
                print("El ID de pedido ingresado no es válido. Por favor, ingrese un ID válido.")
                input("Presiona Enter para intentar nuevamente...")  # Pausa para que el usuario pueda leer el mensaje de error
                limpiar_pantalla()


"""
    Esta función muestra un menú de opciones para el usuario "Gerentes". El usuario puede seleccionar entre consultar los pedidos por estatus o cambiar el estatus de un pedido. El usuario puede salir del menú seleccionando la opción 3. En caso de seleccionar una opción no válida, se mostrará un mensaje de error y se le pedirá al usuario que ingrese una opción válida.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: nada
"""
def Menu_Gerentes(conexion):
    bucle = 1
    while bucle != 0:
        opcion = Opciones_Gerentes()
        limpiar_pantalla()
        match opcion:
            case 1: # Consultar pedidos
                Consultar_Status_Pedidos(conexion)

            case 2: # Cambiar estatus del pedido
                Cambiar_Estatus_Pedido(conexion)

            case 3: # Registrar Repartidor
                Registrar_Repartidor(conexion)

            case 4: #Salir del programa
                print("Saliendo del programa. ¡Hasta luego!")
                conexion.dispose()  # Cerrar la conexión a la base de datos
                bucle = 0
            case _:
                print("Opción no válida. Por favor, selecciona una opción válida.")

""""
    Esta función muestra un menú de opciones para el usuario "Gerentes". El usuario puede seleccionar entre consultar los pedidos por estatus o cambiar el estatus de un pedido. El usuario puede salir del menú seleccionando la opción 3. En caso de seleccionar una opción no válida, se mostrará un mensaje de error y se le pedirá al usuario que ingrese una opción válida.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: nada
"""
def Opciones_Gerentes():
    print("1. Consultar pedidos")
    print("2. Cambiar estatus del pedido")
    print("3. Registrar Repartidor")
    print("4. Salir")
    opcion = int(input("Ingresa tu opción: "))
    return opcion

"""
    Esta función se encarga de consultar los pedidos por estatus. El usuario selecciona un estatus de pedido y luego ingresa el ID del pedido que desea consultar. La función valida que el ID del pedido ingresado exista en la base de datos y que el estatus seleccionado sea válido. Si ambas validaciones son exitosas, se llama al procedimiento almacenado "sp_consultar_pedidos_gerente" para obtener la información del pedido y mostrarla en la terminal. Si alguna de las validaciones falla, se muestra un mensaje de error y se regresa al menú principal.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: Ninguno
"""
def Consultar_Status_Pedidos(conexion):
    Opciones_Estatus = ["En preparacion", "En camino", "Entregado", "Cancelado", "Registrado"]
    bucle = 1
    while True:
        seleccion_estatus = input("Ingrese el estatus de los pedidos que desea consultar (En preparación, En camino, Entregado, Cancelado o Registrado):\n")
        if seleccion_estatus in Opciones_Estatus:
            break
        else:
            print("Estatus no válido. Por favor, ingrese un estatus válido.")
            input("Presiona Enter para intentar nuevamente...")  # Pausa para que el usuario pueda leer el mensaje de error
            limpiar_pantalla()
    with conexion.connect() as connection:
        consulta_id_pedidos = sqlalchemy.text("SELECT * FROM registro_pedidos;")
        resultado_id_pedidos = pd.read_sql_query(consulta_id_pedidos, connection)
        lista_id_pedidos = resultado_id_pedidos['id_pedido'].tolist() # Convertir la columna 'id_pedido' del DataFrame resultado_id_pedidos en una lista
        while bucle != 0:
            id_pedido = int(input("Ingrese el ID del pedido que desea consultar: "))
            if id_pedido in lista_id_pedidos:
                consulta = sqlalchemy.text("CALL sp_consultar_pedidos_gerente(:p_id_pedido, :p_estado_seguimiento);")
                resultado = pd.read_sql_query(consulta, connection, params={"p_id_pedido": id_pedido, "p_estado_seguimiento": seleccion_estatus})
                if resultado.empty:
                    print(f"No se encontraron pedidos con ID {id_pedido} y estatus '{seleccion_estatus}'.")
                else:
                    print(resultado)
                bucle = 0
            else:
                print("El ID de pedido ingresado no es válido. Por favor, ingrese un ID válido.")
                input("Presiona Enter para intentar nuevamente...")  # Pausa para que el usuario pueda leer el mensaje de error
                limpiar_pantalla()
        input("Presiona Enter para continuar")  # Pausa para que el usuario pueda leer la información de los pedidos
        limpiar_pantalla()

"""
    Esta función se encarga de consultar los ID de los pedidos existentes en la base de datos. Se ejecuta una consulta SQL para obtener todos los registros de la tabla "registro_pedidos" y se extrae la columna "id_pedido" para convertirla en una lista de Python. Esta lista se utiliza posteriormente para validar la entrada del usuario al consultar o modificar el estatus de un pedido.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: lista_id_pedidos[list] - Lista con los ID de los pedidos existentes en la base de datos.
"""
def Consultar_ids_pedidos(conexion):
    with conexion.connect() as connection:
        consulta_id_pedidos = sqlalchemy.text("SELECT * FROM registro_pedidos;")
        resultado_id_pedidos = pd.read_sql_query(consulta_id_pedidos, connection)
    lista_id_pedidos = resultado_id_pedidos['id_pedido'].tolist() # Convertir la columna 'id_pedido' del DataFrame resultado_id_pedidos en una lista de Python.
    return lista_id_pedidos

"""
    Esta función se encarga de cambiar el estatus de un pedido a un nuevo estatus seleccionado por el usuario. Primero, se muestra una lista de estatus disponibles y se solicita al usuario que seleccione uno. Luego, se verifica que el ID del pedido ingresado por el usuario sea válido. Si ambas verificaciones son exitosas, se llama al procedimiento almacenado "sp_cambiar_estatus_pedido" para cambiar el estatus del pedido. Si alguna de las verificaciones falla, se muestra un mensaje de error y se regresa al menú principal.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: Ninguno
"""
def Cambiar_Estatus_Pedido(conexion):
    Opciones_Estatus = ["En preparacion", "En camino", "Entregado", "Cancelado"]
    bucle = 1
    lista_id_pedidos = Consultar_ids_pedidos(conexion)
    while True:
        print(Opciones_Estatus)
        Estatus = input("Ingrese el estado al que desea cambiar el pedido: ")
        if Estatus in Opciones_Estatus:
            break
        else:
            print("Elija una opcion valida de estatus")
            limpiar_pantalla()
            input("Presione ENTER para continuar")
    with conexion.connect() as connection:
        while bucle != 0:
            id_pedido = int(input("Ingrese el ID del pedido al que desea cambiar el estatus: "))
            if id_pedido in lista_id_pedidos:
                bucle = 0
            else:
                print("El ID de pedido ingresado no es válido. Favor de ingresar un ID válido.")
                input("Presiona Enter para intentar nuevamente...")  # Pausa para que el usuario pueda leer el mensaje de error
                limpiar_pantalla()
        Cambio_estatus = sqlalchemy.text("CALL sp_cambiar_estatus_pedido(:p_id_pedido, :p_nuevo_estatus);")
        resultado_cambio_estatus = pd.read_sql_query(Cambio_estatus, connection, params={"p_id_pedido": id_pedido, "p_nuevo_estatus": Estatus})
        if resultado_cambio_estatus.empty:
            print(f"No se pudo cambiar el estatus del pedido con ID {id_pedido} a '{Estatus}'.")
        else:
            print(resultado_cambio_estatus)
            connection.commit()  # Confirmar los cambios en la base de datos
            input("Presiona Enter para continuar...")  # Pausa para que el usuario pueda leer la información del cambio de estatus
            limpiar_pantalla()

"""
    Esta función se encarga de registrar un nuevo repartidor en la base de datos. Solicita al usuario que ingrese el nombre, 
    apellido, tipo de vehículo y placas del repartidor. Luego, se ejecuta una sentencia SQL para insertar los datos del repartidor 
    en la tabla "repartidor". Si el registro es exitoso, se muestra un mensaje de confirmación. En caso de error, 
    se muestra un mensaje de error y se regresa al menú principal. El usuario tiene la opción de registrar otro repartidor o regresar 
    al menú principal después de cada intento.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: Ninguno
"""
def Registrar_Repartidor(conexion):
    bucle = 1

    while bucle != 0:
        try:
            nombre, Apellido, Vehiculo, Placas = Insertar_Repartidores()
            with conexion.begin() as connection:
                sentencia = sqlalchemy.text("INSERT INTO repartidor (Nombre_Repartidor, Apellido, Vehiculo, Placas) VALUES (:Nombre_Repartidor, :Apellido, :Vehiculo, :Placas)")
                connection.execute(sentencia, {"Nombre_Repartidor": nombre, "Apellido": Apellido, "Vehiculo": Vehiculo, "Placas": Placas})
                print("Repartidor registrado exitosamente.")
                connection.commit()  # Confirmar los cambios en la base de datos
        except Exception as e:
            print(f"Error al registrar el repartidor: {e}")
            input("Presione ENTER para continuar")
            limpiar_pantalla()
        if input("¿Deseas registrar otro repartidor? (s/n): ").lower() == 'n':
            bucle = 0
            print("Regresando al menú principal.")

"""
    Esta función solicita al usuario que ingrese los datos necesarios para registrar un nuevo repartidor en la base de datos.
    Los datos solicitados incluyen el nombre, apellido, tipo de vehículo y placas del repartidor
        Argumentos de entrada: Ninguno
        Retorno: Tupla con los datos del repartidor (nombre, Apellido, Vehiculo, Placas).
"""
def Insertar_Repartidores():
    nombre = input("Ingrese el nombre del repartidor: ")
    Apellido = input("Ingrese el apellido del repartidor: ")
    Vehiculo = input("Ingrese el tipo de vehículo del repartidor: ")
    Placas = input("Ingrese las placas del vehículo del repartidor: ")
    return nombre, Apellido, Vehiculo, Placas

"""
    Esta función muestra un menú de opciones para el usuario "Gerentes". El usuario puede seleccionar entre consultar los pedidos por estatus o cambiar el estatus de un pedido. El usuario puede salir del menú seleccionando la opción 3. En caso de seleccionar una opción no válida, se mostrará un mensaje de error y se le pedirá al usuario que ingrese una opción válida.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: nada
"""
def Menu_Repartidores(conexion):
    bucle = 1
    while bucle != 0:
        opcion = Opciones_Repartidores()
        limpiar_pantalla()
        match opcion:
            case 1: # Consultar pedidos asignados
                Consultar_Pedidos_Repartidor(conexion)

            case 2: # Cambiar estatus del pedido a entregado
                Cambiar_Estatus_Entregado(conexion)

            case 3: #Salir del programa
                print("Cerrando sesión.")
                conexion.dispose()  # Cerrar la conexión a la base de datos
                bucle = 0
            case _:
                print("Opción no válida. Por favor, selecciona una opción válida.")

"""
    Esta función muestra un menú de opciones para el usuario "Repartidores". El usuario puede seleccionar entre consultar los pedidos asignados a su ID de repartidor o cambiar el estatus de un pedido a "Entregado". El usuario puede salir del menú seleccionando la opción 3. En caso de seleccionar una opción no válida, se mostrará un mensaje de error y se le pedirá al usuario que ingrese una opción válida.
        Parametros de entrada: Ninguno
        Retorno: Opción seleccionada por el usuario (int).
"""
def Opciones_Repartidores():
    print("1. Consultar pedidos asignados")
    print("2. Cambiar estatus del pedido a entregado")
    print("3. Salir")
    opcion = int(input("Ingresa tu opción: "))
    return opcion

"""
    Esta función se encarga de consultar los pedidos asignados a un repartidor específico. Primero, verifica que el ID del repartidor ingresado por el usuario sea válido. Luego, llama al procedimiento almacenado "sp_consultar_pedidos_repartidor" para obtener los pedidos asignados al repartidor y muestra los resultados en la terminal. Si no se encuentran pedidos asignados al repartidor, se muestra un mensaje indicando que no hay pedidos asignados.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: Ninguno
"""
def Consultar_Pedidos_Repartidor(conexion):
    id_repartidor = Verificar_Repartidor(conexion)
    with conexion.connect() as connection:
        consulta = sqlalchemy.text("CALL sp_consultar_pedidos_repartidor(:p_id_repartidor);")
        resultado = pd.read_sql_query(consulta, connection, params={"p_id_repartidor": id_repartidor})
        if resultado.empty:
            print(f"No se encontraron pedidos asignados al repartidor con ID {id_repartidor}.")
        else:
            print(resultado)


"""
    Esta función se encarga de verificar que el ID del repartidor ingresado por el usuario sea válido, es decir, que exista en la base de datos. 
    Si el ID del repartidor es válido, se retorna el ID del repartidor. Si el ID del repartidor no es válido, se muestra un mensaje de error y se le pide al usuario que ingrese un ID válido hasta que lo haga correctamente.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: id_repartidor[int] - ID del repartidor ingresado por el usuario y verificado como válido.
"""
def Verificar_Repartidor(conexion):
    bucle = 1
    with conexion.connect() as connection:
        consulta_repartidores = sqlalchemy.text("SELECT * FROM repartidor;")
        resultado_repartidores = pd.read_sql_query(consulta_repartidores, connection)
        lista_id_repartidores = resultado_repartidores['id_repartidor'].tolist() # Convertir la columna 'ID_Repartidor' del DataFrame resultado_repartidores en una lista de Python.
    while bucle != 0:
        id_repartidor = int(input("Ingrese su ID de repartidor: "))
        if id_repartidor in lista_id_repartidores:
            print(f"ID de repartidor {id_repartidor} válido.")
            bucle = 0
            input("Presione ENTER para continuar...")
            limpiar_pantalla()
        else:
            print("El ID de repartidor ingresado no es válido. Por favor, ingrese un ID válido.")
            input("Presiona Enter para intentar nuevamente...")  # Pausa para que el usuario pueda leer el mensaje de error
            limpiar_pantalla()
    return id_repartidor


"""
    Esta función se encarga de cambiar el estatus de un pedido a "Entregado". Primero, verifica que el ID del repartidor sea válido y que el ID del pedido ingresado corresponda a un pedido que se encuentra en estado "En camino". Si ambas verificaciones son exitosas, se llama al procedimiento almacenado "sp_finalizar_entrega" para cambiar el estatus del pedido a "Entregado". Si alguna de las verificaciones falla, se muestra un mensaje de error y se regresa al menú principal.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: Ninguno
"""
def Cambiar_Estatus_Entregado(conexion):
    id_repartidor = Verificar_Repartidor(conexion)
    id_pedido, verificacion = Verificar_Pedido_EnCamino(conexion)
    if verificacion:
        with conexion.connect() as conection:
            Cambio_estatus_pedido = sqlalchemy.text("CALL sp_finalizar_entrega(:p_id_pedido);")
            resultado = pd.read_sql_query(Cambio_estatus_pedido, conection, params={"p_id_pedido": id_pedido})
            print(resultado)
            conection.commit()  # Confirmar los cambios en la base de datos
            input("Presiona Enter para continuar...")  # Pausa para que el usuario pueda leer la información del cambio de estatus
            limpiar_pantalla()
    else:
        input("Presiona Enter para continuar...")
        limpiar_pantalla()

"""
    Esta función se encarga de verificar si el ID del pedido ingresado por el repartidor corresponde a un pedido que se encuentra en estado "En camino".
    Si el ID del pedido es válido, se retorna el ID del pedido y un valor booleano True. Si el ID del pedido no es válido, se muestra un mensaje de error y se retorna None junto con False.
        Parametros de entrada: conexion (sqlalchemy.engine.Engine) - Motor de conexión a la base de datos.
        Retorno: Tupla (id_pedido[int], verificacion[bool])
"""
def Verificar_Pedido_EnCamino(conexion):
    with conexion.connect() as connection:
        consulta_pedidos_en_camino = sqlalchemy.text("SELECT * FROM registro_pedidos WHERE estado_seguimiento = 'En camino';")
        resultado_pedidos_en_camino = pd.read_sql_query(consulta_pedidos_en_camino, connection)
        lista_id_pedidos_en_camino = resultado_pedidos_en_camino['id_pedido'].tolist() # Convertir la columna 'id_pedido' del DataFrame resultado_pedidos_en_camino en una lista de Python.
    chequeo = int(input("Ingresa el id del pedido: "))
    if chequeo in lista_id_pedidos_en_camino:
        return chequeo, True
    else:
        print("EL id no se encuentra entre los pedidos en camino. saliendo al menu")
        return None, False


# inicio del programa
while bucle_Principal != 0:
    username, engine = Autentificacion()
    match username:
        case 'Clientes':
            print("Autenticación exitosa para el usuario 'Clientes'. Accediendo a la base de datos.")
            Menu_Clientes(engine)
        case 'Repartidores':
            print("Autenticación exitosa para el usuario 'Repartidores'. Accediendo a la base de datos.")
            Menu_Repartidores(engine)
        case 'Gerentes':
            print("Autenticación exitosa para el usuario 'Gerentes'. Accediendo a la base de datos.")
            Menu_Gerentes(engine)
        case _:
            print("Usuario no reconocido. Por favor, ingresa un usuario válido.")
            
    if input("Desea continuar con el programa? (s/n): ") == 'n':
        exit()  # Salir del programa si el usuario no desea continuar
