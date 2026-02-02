-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 06-05-2025 a las 17:11:11
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `efiwii_grupon`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `cursos`
--

CREATE TABLE `cursos` (
  `id` int(11) NOT NULL,
  `nombre` varchar(100) NOT NULL,
  `descripcion` text DEFAULT NULL,
  `duracion` varchar(50) DEFAULT NULL,
  `disponibilidad` tinyint(1) DEFAULT 1,
  `imagen` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `cursos`
--

INSERT INTO `cursos` (`id`, `nombre`, `descripcion`, `duracion`, `disponibilidad`, `imagen`) VALUES
(1, 'Curso de Python', 'Curso para aprender Python desde cero.', '10 horas', 1, 'uploads/courses/course_1_fondo1.jpg'),
(2, 'Bases de Datos', 'Aprende diseño y consultas SQL.', '15 horas', 1, 'uploads/courses/course_2_3.png'),
(3, 'CURSO EN R', 'Aprende lo fundamental de R con los mejores expertos.', '20h', 1, NULL),
(4, 'CURSO EN POWER BY', 'Proximamente...', '15h', 0, NULL),
(5, 'ANTONIOS II', 'asi.', '12h', 1, 'uploads/courses/course_5_2.jpg'),
(6, 'PACHANGAS', 'pachangas arapiles 24', '11h', 1, NULL),
(7, 'COMO SERVIR ', 'Aprende a servir', '200h', 1, NULL),
(8, 'CURSO EN C+', 'Aprende lo fundamental de C+ con los mejores expertos.', '25h', 1, NULL);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `inscripciones`
--

CREATE TABLE `inscripciones` (
  `id` int(11) NOT NULL,
  `id_usuario` int(11) DEFAULT NULL,
  `id_curso` int(11) DEFAULT NULL,
  `fecha_inscripcion` datetime DEFAULT current_timestamp(),
  `rol` varchar(20) DEFAULT 'alumno'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `inscripciones`
--

INSERT INTO `inscripciones` (`id`, `id_usuario`, `id_curso`, `fecha_inscripcion`, `rol`) VALUES
(1, 3, 1, '2025-04-15 12:20:30', 'alumno'),
(2, 3, 2, '2025-04-15 12:20:30', 'alumno'),
(9, 11, 1, '2025-04-22 17:21:42', 'alumno'),
(10, 11, 2, '2025-04-22 18:32:05', 'alumno'),
(11, 11, 3, '2025-04-22 18:32:10', 'alumno'),
(12, 13, 6, '2025-04-23 17:09:38', 'alumno'),
(14, 14, 1, '2025-04-24 09:53:18', 'alumno'),
(17, 15, 2, '2025-04-24 10:53:05', 'alumno'),
(19, 6, 1, '2025-04-24 11:09:36', 'Profesor'),
(21, 7, 2, '2025-04-24 11:13:08', 'alumno'),
(23, 16, 5, '2025-04-30 16:37:50', 'Profesor'),
(24, 6, 6, '2025-04-30 16:38:07', 'alumno'),
(25, 16, 1, '2025-05-03 13:25:11', 'Profesor'),
(26, 14, 6, '2025-05-03 13:26:00', 'alumno'),
(27, 15, 3, '2025-05-03 13:44:54', 'alumno'),
(29, 18, 7, '2025-05-05 22:07:23', 'Profesor'),
(30, 15, 7, '2025-05-05 22:07:39', 'alumno'),
(31, 19, 2, '2025-05-06 11:03:53', 'Profesor');

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `system_logs`
--

CREATE TABLE `system_logs` (
  `id` int(11) NOT NULL,
  `fecha` datetime NOT NULL DEFAULT current_timestamp(),
  `tipo` varchar(20) NOT NULL,
  `usuario` varchar(100) DEFAULT NULL,
  `mensaje` text NOT NULL,
  `ip` varchar(45) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `system_logs`
--

-- system_logs: demo data removed (contained personal data)

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usuarios`
--

CREATE TABLE `usuarios` (
  `id` int(11) NOT NULL,
  `id_rol` int(11) DEFAULT NULL,
  `tipo` varchar(50) NOT NULL,
  `nombre` varchar(50) NOT NULL,
  `apellido` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `contrasena` varchar(255) NOT NULL,
  `fecha_creacion` datetime DEFAULT current_timestamp(),
  `fecha_mod` datetime DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  `habilitado` tinyint(1) DEFAULT 1,
  `activo` tinyint(1) DEFAULT 0,
  `imagen` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `usuarios`
--

INSERT INTO `usuarios` (`id`, `id_rol`, `tipo`, `nombre`, `apellido`, `email`, `contrasena`, `fecha_creacion`, `fecha_mod`, `habilitado`, `activo`, `imagen`) VALUES
(1, 1, 'super', 'Super', 'Admin', 'user1@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-15 12:20:30', '2025-05-06 10:45:19', 1, 0, NULL),
(2, 2, 'admin', 'Admin', 'Uno', 'user2@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-15 12:20:30', '2025-04-15 12:20:30', 1, 0, NULL),
(3, 3, 'user', 'Demo', 'User3', 'user3@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-15 12:20:30', '2025-05-03 13:48:56', 1, 0, NULL),
(4, 3, 'user', 'Demo', 'User4', 'user4@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-15 13:23:57', '2025-04-15 13:23:57', 1, 0, NULL),
(5, 3, 'user', 'Demo', 'User5', 'user5@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-15 14:24:29', '2025-04-15 14:24:29', 1, 0, NULL),
(6, 2, 'user', 'Demo', 'User6', 'user6@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-15 14:25:48', '2025-05-06 11:18:20', 1, 0, NULL),
(7, 3, 'user', 'Demo', 'User7', 'user7@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-15 15:27:48', '2025-05-06 11:18:20', 1, 0, NULL),
(8, 3, 'user', 'Demo', 'User8', 'user8@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-15 15:28:28', '2025-04-15 15:34:01', 1, 0, NULL),
(9, 3, 'user', 'Demo', 'User9', 'user9@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-15 15:29:21', '2025-04-15 15:34:01', 1, 0, NULL),
(11, 3, 'user', 'Demo', 'User11', 'user11@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-22 17:20:49', '2025-04-23 17:06:45', 1, 0, NULL),
(12, 3, 'user', 'Demo', 'User12', 'user12@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-23 17:07:47', '2025-04-23 17:07:47', 1, 0, NULL),
(13, 3, 'user', 'Demo', 'User13', 'user13@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-23 17:08:51', '2025-04-23 18:04:07', 1, 0, NULL),
(14, 3, 'user', 'Demo', 'User14', 'user14@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-24 09:52:56', '2025-05-06 11:18:20', 1, 0, NULL),
(15, 1, 'user', 'Demo', 'User15', 'user15@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-24 10:35:45', '2025-05-06 15:45:54', 1, 1, NULL),
(16, 2, 'admin', 'Demo', 'User16', 'user16@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-04-30 16:37:50', '2025-04-30 18:48:56', 1, 0, NULL),
(17, 3, 'user', 'Demo', 'User17', 'user17@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-05-05 16:53:53', '2025-05-05 22:02:53', 1, 0, NULL),
(18, 2, 'admin', 'Demo', 'User18', 'user18@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-05-05 22:07:23', '2025-05-06 11:18:20', 1, 0, NULL),
(19, 2, 'admin', 'Demo', 'User19', 'user19@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-05-06 11:03:53', '2025-05-06 11:03:53', 1, 0, NULL),
(21, 3, 'user', 'Demo', 'User21', 'user21@example.com', '0ead2060b65992dca4769af601a1b3a35ef38cfad2c2c465bb160ea764157c5d', '2025-05-06 11:20:11', '2025-05-06 15:45:00', 1, 0, NULL);

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `usu_rol`
--

CREATE TABLE `usu_rol` (
  `id` int(11) NOT NULL,
  `nombre` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `usu_rol`
--

INSERT INTO `usu_rol` (`id`, `nombre`) VALUES
(1, 'super'),
(2, 'admin'),
(3, 'user');

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `cursos`
--
ALTER TABLE `cursos`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `inscripciones`
--
ALTER TABLE `inscripciones`
  ADD PRIMARY KEY (`id`),
  ADD KEY `id_usuario` (`id_usuario`),
  ADD KEY `id_curso` (`id_curso`);

--
-- Indices de la tabla `system_logs`
--
ALTER TABLE `system_logs`
  ADD PRIMARY KEY (`id`);

--
-- Indices de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email` (`email`),
  ADD KEY `id_rol` (`id_rol`);

--
-- Indices de la tabla `usu_rol`
--
ALTER TABLE `usu_rol`
  ADD PRIMARY KEY (`id`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `cursos`
--
ALTER TABLE `cursos`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT de la tabla `inscripciones`
--
ALTER TABLE `inscripciones`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=32;

--
-- AUTO_INCREMENT de la tabla `system_logs`
--
ALTER TABLE `system_logs`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=119;

--
-- AUTO_INCREMENT de la tabla `usuarios`
--
ALTER TABLE `usuarios`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=22;

--
-- AUTO_INCREMENT de la tabla `usu_rol`
--
ALTER TABLE `usu_rol`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- Restricciones para tablas volcadas
--

--
-- Filtros para la tabla `inscripciones`
--
ALTER TABLE `inscripciones`
  ADD CONSTRAINT `inscripciones_ibfk_1` FOREIGN KEY (`id_usuario`) REFERENCES `usuarios` (`id`),
  ADD CONSTRAINT `inscripciones_ibfk_2` FOREIGN KEY (`id_curso`) REFERENCES `cursos` (`id`);

--
-- Filtros para la tabla `usuarios`
--
ALTER TABLE `usuarios`
  ADD CONSTRAINT `usuarios_ibfk_1` FOREIGN KEY (`id_rol`) REFERENCES `usu_rol` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
