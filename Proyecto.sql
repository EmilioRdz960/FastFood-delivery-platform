-- Este archivo contiene el codigo SQL para la cracion de la base de datos, tablas, procedimientos almacenados y 
-- pruebas para la manipulacion y estructuracion de datos.
-- Autores: Emilio Rodriguez, Joseline Castillo Adan, Adrian Gomez Espinosa

#CREACION DE LA BASE DE DATOS Y USO
CREATE DATABASE proyecto_bd;
USE proyecto_bd;

CREATE USER 'Clientes'@'localhost'
IDENTIFIED BY 'Clientes1234';
GRANT SELECT, INSERT, UPDATE, EXECUTE ON `proyecto_bd`.* TO 'Clientes'@'localhost';

CREATE USER 'Gerentes'@'localhost'
IDENTIFIED BY 'Gerentes1234';
GRANT SELECT, UPDATE, INSERT, EXECUTE ON `proyecto_bd`.* TO 'Gerentes'@'localhost';

CREATE USER 'Repartidores'@'localhost'
IDENTIFIED BY 'Repartidores1234';
GRANT SELECT, UPDATE, EXECUTE ON `proyecto_bd`.* TO 'Repartidores'@'localhost';

DROP TABLE IF EXISTS detalle_pedido;
DROP TABLE IF EXISTS registro_pedidos;
DROP TABLE IF EXISTS repartidor;
DROP TABLE IF EXISTS catalogo_platillos;
DROP TABLE IF EXISTS datos_cliente;

# Creacion Tabla Clientes
CREATE TABLE Datos_Cliente(
ID_Cliente INT PRIMARY KEY AUTO_INCREMENT,
Nombre VARCHAR(30) NOT NULL,
Apellido_Patern VARCHAR(50) NOT NULL,
Direccion VARCHAR(100) NOT NULL,
Telefono VARCHAR(10) NOT NULL,
Email VARCHAR(50) NOT NULL,
Contrasena VARCHAR(25) NOT NULL,
No_TarjetaCred VARCHAR(16) NOT NULL);

CREATE TABLE Repartidor(
id_repartidor INT PRIMARY KEY AUTO_INCREMENT,
Nombre_Repartidor VARCHAR(50) NOT NULL,
Apellido VARCHAR(50) NOT NULL,
Vehiculo VARCHAR(40) NOT NULL,
Placas VARCHAR(10) NOT NULL
);

# Registrar Pedido
-- Catálogo de Platillos 
CREATE TABLE catalogo_platillos (
    id_platillo INT AUTO_INCREMENT PRIMARY KEY,
    Nombre_Platillo VARCHAR(100) NOT NULL,
    Precio DECIMAL(10,2) NOT NULL);

--  Tabla de Pedidos 
CREATE TABLE registro_pedidos (
    id_pedido INT AUTO_INCREMENT PRIMARY KEY,
    id_cliente INT NOT NULL,
    fecha_registro DATETIME DEFAULT CURRENT_TIMESTAMP,
    total_cuenta DECIMAL(10,2) DEFAULT 0.00,
    estado_seguimiento VARCHAR(20) DEFAULT 'REGISTRADO',
    id_repartidor INT DEFAULT NULL,
    CONSTRAINT fk_registro_pedidos_cliente
        FOREIGN KEY (id_cliente) REFERENCES Datos_Cliente(ID_Cliente),
    CONSTRAINT fk_registro_pedidos_repartidor
        FOREIGN KEY (id_repartidor) REFERENCES Repartidor(id_repartidor));

-- 3. Tabla indicadores de cantidades
CREATE TABLE detalle_pedido (
    id_detalle INT AUTO_INCREMENT PRIMARY KEY,
    id_pedido INT,      -- Solo la columna, como en tus apuntes
    id_platillo INT,    -- Solo la columna
    cantidad INT NOT NULL,
    precio_unitario DECIMAL(10,2),
    subtotal DECIMAL(10,2),
    CONSTRAINT fk_detalle_pedido_pedido
        FOREIGN KEY (id_pedido) REFERENCES registro_pedidos(id_pedido),
    CONSTRAINT fk_detalle_pedido_platillo
        FOREIGN KEY (id_platillo) REFERENCES catalogo_platillos(id_platillo));
/*
SELECT * FROM Datos_Cliente;
SELECT * FROM Repartidor;
SELECT * FROM catalogo_platillos;
SELECT * FROM registro_pedidos;
SELECT * FROM detalle_pedido;
*/

# Inserts
-- Insert de platillos
INSERT INTO catalogo_platillos (Nombre_Platillo, Precio) VALUES 
('Chilaquiles Verdes', 120.50),
('Torta de Tamal', 90),
('Enchiladas Verdes', 120),
('Molletes', 115),
('Milanesa de Res', 150);

-- Insert de Repartidores (Minimo 2, requisito)
INSERT INTO Repartidor(Nombre_Repartidor, Apellido, Vehiculo, Placas)
VALUES("Juan", 'Alberto Munguia', 'moto', 'fgt675'),
("Carlos", 'Santana', 'Automovil', 'IUY987');

# Procedimientos almacenados
DROP PROCEDURE IF EXISTS actualizar_cliente; --
DROP PROCEDURE IF EXISTS sp_iniciar_registro_pedido; --
DROP PROCEDURE IF EXISTS sp_registrar_detalle_item; --
DROP PROCEDURE IF EXISTS sp_seguimiento_pedido; --
DROP PROCEDURE IF EXISTS sp_consultar_pedidos_gerente; --
DROP PROCEDURE IF EXISTS sp_cambiar_estatus_pedido; --
DROP PROCEDURE IF EXISTS sp_consultar_pedidos_repartidor;



-- Procedimiento almacenado para actualizar registros
DELIMITER $$
CREATE PROCEDURE actualizar_cliente(
    IN in_id INT,
    IN in_Nombre VARCHAR(100),
    IN in_Apellido_Patern VARCHAR(30),
    IN in_Direccion VARCHAR(100),
    IN in_Telefono VARCHAR(10),
    IN in_Email VARCHAR(50),
    IN in_Contrasena VARCHAR(25),
    IN in_No_TarjetaCred VARCHAR(16)
)
BEGIN
    UPDATE Datos_Cliente
    SET Nombre = in_Nombre,
		Apellido_Patern = in_Apellido_Patern,
		Direccion = in_Direccion,
        Telefono = in_Telefono,
        Email = in_Email,
        Contrasena = in_Contrasena,
        No_TarjetaCred = in_No_TarjetaCred
        WHERE ID_Cliente = in_id;
END$$
DELIMITER ;

# Pruebas
#CALL actualizar_cliente(1, 'Hola', 'Chivas', 'erererererer', '55151515', 'Correo@gamil.com',  'RonaldoNazario2016','0987654321');

-- Para iniciar el pedido y obtener el número automático
DELIMITER $$
-- Este procedimiento inicia el registro de un pedido y devuelve el número de pedido generado automáticamente
-- Argumentos de entrada: id_cliente INT
-- Argumento de salida: p_num_generado INT (id del pedido creado)
-- Flujo:
-- 1) Inserta un pedido con el cliente recibido.
-- 2) Obtiene el ID autogenerado con LAST_INSERT_ID().
-- 3) Guarda ese ID en el parámetro OUT para reutilizarlo en otros procedimientos.
CREATE PROCEDURE sp_iniciar_registro_pedido(IN p_id_cliente INT, OUT p_num_generado INT)
BEGIN
    -- Crea el pedido base y deja estado/fecha con valores por defecto de la tabla
    INSERT INTO registro_pedidos (id_cliente) VALUES (p_id_cliente);
    -- Devuelve el número de pedido recién creado
        SET p_num_generado = LAST_INSERT_ID();
END$$

-- Este procedimiento agrega un platillo al detalle de un pedido existente.
-- Argumentos de entrada:
-- p_id_pedido  -> número del pedido al que se le agrega el item
-- p_id_platillo -> platillo elegido del catálogo
-- p_cantidad   -> cantidad solicitada de ese platillo
-- Flujo:
-- 1) Consulta el precio del platillo.
-- 2) Inserta el detalle (cantidad, precio unitario y subtotal).
-- 3) Recalcula y actualiza el total del pedido.
CREATE PROCEDURE sp_registrar_detalle_item(
    IN p_id_pedido INT,
    IN p_id_platillo INT,
    IN p_cantidad INT)
BEGIN
    DECLARE v_precio_lista DECIMAL(10,2);
	-- Obtiene el precio actual del platillo seleccionado
	SELECT precio INTO v_precio_lista 
    FROM catalogo_platillos 
    WHERE id_platillo = p_id_platillo;
    
    -- Registra el detalle y calcula subtotal = precio * cantidad
    INSERT INTO detalle_pedido (id_pedido, id_platillo, cantidad, precio_unitario, subtotal)
    VALUES (p_id_pedido, p_id_platillo, p_cantidad, v_precio_lista, (v_precio_lista * p_cantidad));
    
    -- Actualiza el total general del pedido sumando todos sus subtotales
    UPDATE registro_pedidos 
    SET total_cuenta = (SELECT SUM(subtotal) FROM detalle_pedido WHERE id_pedido = p_id_pedido)
    WHERE id_pedido = p_id_pedido;
END$$
DELIMITER ;

-- Pruebas
-- Recibe como primer argumento el id de un cliente, el segundo argumento regresa un valor id generado por el Procedure
#CALL sp_iniciar_registro_pedido(1, @id);

-- Recibe  como parametros el ultimo id retornado por la funcion anterior, de segundo argumento el id del platillo, tercer argumento la cantidad del platillo
#CALL sp_registrar_detalle_item(@id, 4, 3); 

/* B) Seguimiento de pedido (CLIENTE)*/
DELIMITER $$
CREATE PROCEDURE sp_seguimiento_pedido(IN p_id_pedido INT)
BEGIN

    SELECT 
        p.id_pedido AS 'Número de Pedido',
        p.fecha_registro AS 'Fecha y Hora',
        p.estado_seguimiento AS 'Estado del Pedido'
	FROM registro_pedidos p INNER JOIN Datos_Cliente c ON p.id_cliente = c.id_cliente
	WHERE p.id_pedido = p_id_pedido AND p.estado_seguimiento IN ('En preparacion', 'En camino', 'Entregado', 'Cancelado');
    
END $$
DELIMITER ;

 -- Prueba
 -- Argumento de entrada: pedido id INT
#CALL sp_seguimiento_pedido(1);


/*Gerente consulta pedidos*/
DELIMITER $$
CREATE PROCEDURE sp_consultar_pedidos_gerente(IN p_numero_pedido INT, IN p_estado VARCHAR(20))
BEGIN

    SELECT
        p.id_pedido AS 'Número de Pedido',
        c.Nombre AS 'Cliente',
        cp.Nombre_Platillo AS 'Platillo',
        dp.cantidad AS 'Cantidad',
        p.estado_seguimiento AS 'Estatus'
        
    FROM registro_pedidos p INNER JOIN Datos_Cliente c ON p.id_cliente = c.id_cliente
	INNER JOIN detalle_pedido dp ON p.id_pedido = dp.id_pedido
	INNER JOIN catalogo_platillos cp ON dp.id_platillo = cp.id_platillo
    WHERE p.id_pedido = p_numero_pedido AND p.estado_seguimiento = p_estado
    ORDER BY p.id_pedido;

END $$
DELIMITER ;

-- Prueba
-- Argumento de entrada: String (id_pedido, En Preparacion)
#CALL sp_consultar_pedidos_gerente(1, 'En preparacion');
#SELECT * FROM registro_pedidos;
#SELECT * FROM registro_pedidos WHERE estado_seguimiento = 'En camino'

/*Gerente cambia estatus*/
-- Procedimiento de cambio de estatus de un pedido
-- Argumentos de entrada: id del pedido, string del estado del pedido(cerrado, en proceso, etc)
-- Este procedimiento permite al gerente cambiar el estado de un pedido y asignar un repartidor si el nuevo estado es 
-- 'En camino'
DELIMITER $$
CREATE PROCEDURE sp_cambiar_estatus_pedido(IN p_id_pedido INT, IN p_nuevo_estado VARCHAR(20))
BEGIN
    DECLARE v_id_repartidor INT DEFAULT NULL;

    IF p_nuevo_estado = 'En camino' THEN
        SELECT id_repartidor
        INTO v_id_repartidor
        FROM Repartidor
        ORDER BY RAND()
        LIMIT 1;

        UPDATE registro_pedidos
        SET estado_seguimiento = p_nuevo_estado,
            id_repartidor = v_id_repartidor
        WHERE id_pedido = p_id_pedido;

        SELECT CONCAT('El pedido #', p_id_pedido,' ahora está en estado: ', p_nuevo_estado,' y fue asignado al repartidor #', v_id_repartidor) AS Resultado;
    ELSE
        UPDATE registro_pedidos
        SET estado_seguimiento = p_nuevo_estado
        WHERE id_pedido = p_id_pedido;

        SELECT CONCAT('El pedido #', p_id_pedido, ' ahora está en estado: ', p_nuevo_estado) 
        AS Resultado;
    END IF;

END $$
DELIMITER ;

#CALL sp_cambiar_estatus_pedido(1,'En preparacion');

-- C) Modulo Repartidor
DELIMITER $$
CREATE PROCEDURE sp_consultar_pedidos_repartidor(IN p_id_repartidor INT)
BEGIN
    
    SELECT 
        p.id_pedido AS 'Número de Pedido',
        c.Nombre AS 'Nombre del Cliente',
        c.No_TarjetaCred AS 'Número de Tarjeta',
        c.Direccion AS 'Dirección de Entrega',
        cp.Nombre_Platillo AS 'Platillo',
        dp.cantidad AS 'Cantidad'
    FROM registro_pedidos p
    INNER JOIN Datos_Cliente c ON p.id_cliente = c.ID_Cliente
    INNER JOIN detalle_pedido dp ON p.id_pedido = dp.id_pedido
    INNER JOIN catalogo_platillos cp ON dp.id_platillo = cp.id_platillo
    WHERE p.estado_seguimiento = 'En camino' AND p.id_repartidor = p_id_repartidor
    ORDER BY p.id_pedido ASC;
END $$
DELIMITER ;

-- Pruebas
#CALL sp_consultar_pedidos_repartidor(2);

-- Actualizar estatus
-- Argumentos de entrada: Argumento 1- No. de pedido
DELIMITER $$
CREATE PROCEDURE sp_finalizar_entrega(IN p_id_pedido INT)
BEGIN
    -- Cambia el estado de 'En camino' a 'Entregado'
    UPDATE registro_pedidos 
    SET estado_seguimiento = 'Entregado'
    WHERE id_pedido = p_id_pedido AND estado_seguimiento = 'En camino';
    
    -- Mensaje de confirmación 
    SELECT CONCAT('Pedido #', p_id_pedido, ' marcado como ENTREGADO') AS Resultado;
END $$
DELIMITER ;