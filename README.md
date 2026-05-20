# Sistema Distribuido de Gestión de Pedidos Tolerante a Fallos

Un proyecto universitario final basado en arquitectura de microservicios. Cuenta con una interfaz web en Next.js, dos servidores backend independientes configurados en FastAPI (Python), una base de datos central en PostgreSQL y un balanceador de carga NGINX para asegurar alta disponibilidad y tolerancia a fallos.

---

## 🚀 Tecnologías y Arquitectura

*   **Frontend:** Next.js (React), Tailwind CSS
*   **Backend:** FastAPI, Pydantic, SQLAlchemy
*   **Base de Datos:** PostgreSQL
*   **Balanceador de Carga:** NGINX
*   **Infraestructura:** Docker y Docker Compose

---

## 🛠️ Requisitos Previos

Para poder desplegar este sistema, asegúrate de tener instalados los siguientes componentes en tu sistema operativo:

*   [Docker](https://docs.docker.com/get-docker/)
*   [Docker Compose](https://docs.docker.com/compose/install/)

---

## 📦 Instrucciones para Desplegar el Sistema

1. **Clonar o descargar el proyecto**
   Abre una terminal y dirígete a la raíz de la carpeta del proyecto.

2. **Levantar los Contenedores**
   Ejecuta el siguiente comando para que Docker descargue las imágenes necesarias, compile el código y encienda todos los servicios en segundo plano:
   ```bash
   sudo docker compose up --build -d
   ```
   *(Nota: Dependiendo de tu sistema operativo, puede que no necesites usar `sudo`)*.

3. **Verificar el Estado**
   Espera unos segundos a que todos los contenedores reporten el estado "Started" u okey.

4. **Acceder a la Aplicación Web**
   Abre el navegador web de tu preferencia e ingresa a:
   👉 **http://localhost:8080**

---

## 📉 Simular una Prueba de Fallo (Tolerancia)

Para comprobar que el balanceador NGINX funciona correctamente derivando la carga, puedes apagar uno de los nodos internamente mientras navegas por la página a través de este comando desde otra pestaña en la terminal:
```bash
sudo docker stop nodo_backend_a
```
Tras esto, oprime el botón visual de "Refrescar" o añade nuevos pedidos en la pantalla. Notarás que el sistema NO se cae, y el panel te indicará que tus consultas están siendo redirigidas automáticamente a través del `Nodo_B`.

---

## 🛑 Detener el Proyecto

Si deseas apagar los servidores y liberar los puertos sin perder la información guardada en la Base de Datos, ejecuta en la terminal:
```bash
sudo docker compose down
```