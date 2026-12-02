# Guía técnica de Docker Lab

## 1. Preparar Windows y Ubuntu

En PowerShell como administrador, instala Ubuntu con WSL si todavía hace falta. Reinicia Windows si lo pide, abre Ubuntu y crea tu usuario de Linux. El listado de WSL permite comprobar que Ubuntu usa la versión 2.

```powershell
wsl --install -d Ubuntu
wsl -l -v
```

Si la columna VERSION muestra 1, convierte la distribución con `wsl --set-version Ubuntu 2`. Si Ubuntu figura con otro nombre, usa el del listado.

Instala [Docker Desktop](https://www.docker.com/products/docker-desktop/) en Windows. Ábrelo y activa Ubuntu en **Settings → Resources → WSL Integration**. Docker Desktop arranca el motor. El comando `sudo systemctl start docker` corresponde a una instalación donde Docker Engine funciona como servicio dentro de Ubuntu.

En Ubuntu, instala las herramientas y verifica que el cliente de Docker se comunique con el servidor.

```bash
sudo apt update
sudo apt install -y git openssl curl
whoami
git --version
docker version
docker compose version
docker run --rm hello-world
```

La salida de Docker debe mostrar **Client** y **Server**. El contenedor de prueba imprime `Hello from Docker!`.

## 2. Entender la estructura

| Ruta | Qué contiene |
|---|---|
| `web/index.html` y `web/default.conf` | Portada y rutas de Nginx hacia la API y el monitor |
| `api/` | Express, cliente PostgreSQL y Dockerfile de Node.js |
| `monitor/` | Flask, psutil, interfaz y Dockerfile de Python |
| `docker-compose.yml` | Imágenes, red, dependencias, puertos y volúmenes |
| `.env.example` y `crear-env.sh` | Plantilla pública y generación local de credenciales |
| `evidencias/` | Capturas del entorno en funcionamiento |

El Dockerfile de la API parte de Node.js 22, copia el manifiesto, instala Express y el cliente PostgreSQL, copia el código y ejecuta `index.js` como usuario `node`. El del monitor parte de Python 3.12, instala Flask, psutil y Gunicorn, copia `app.py` y arranca Gunicorn con un usuario sin privilegios. Nginx, PostgreSQL, pgAdmin y JupyterLab usan imágenes de sus respectivos proyectos.

Compose conecta los servicios a la red `laboratorio`. La API encuentra PostgreSQL como `db:5432` mediante el DNS interno. Nginx dirige `/api/` a `api:3000` y `/monitor/` a `monitor:8000`. La publicación `127.0.0.1:8080:80` dirige el puerto local 8080 al puerto 80 de Nginx. pgAdmin y JupyterLab publican 5050 y 8888, respectivamente.

## 3. Configurar y construir

En la raíz del proyecto, genera las credenciales, valida Compose sin imprimir secretos y construye las imágenes propias. La primera ejecución descarga imágenes base.

```bash
bash crear-env.sh
ls -l .env
docker compose config -q
docker compose up -d --build
docker compose ps -a
```

El archivo `.env` debe aparecer con permisos `-rw-------`. El listado debe mostrar seis servicios en ejecución y PostgreSQL como `healthy`. PostgreSQL inicializa la base `entorno` y el usuario `proyecto` al preparar un volumen vacío. Conserva `.env` para volver a usar sus credenciales.

## 4. Probar cada servicio

### Nginx, Express y PostgreSQL

Abre [la portada](http://localhost:8080). Comprueba que aparezcan los tres integrantes. Consulta la API desde Ubuntu para probar toda la comunicación entre Nginx, Express y PostgreSQL.

```bash
curl --fail --silent --show-error http://localhost:8080/api/estado
```

La respuesta incluye `"api":"OK"`, `"postgres":"OK"`, `"base":"entorno"` y la hora de PostgreSQL.

### Monitor

Abre [el panel](http://localhost:8080/monitor/) y deja que acumule varias lecturas. CPU y memoria corresponden a la vista de Linux en Docker. El disco corresponde al sistema de archivos del monitor. La lista de procesos refleja lo visible desde ese contenedor. Pulsa un PID para ver el TID y los tiempos acumulados de CPU en usuario y en sistema.

### pgAdmin

Abre [pgAdmin](http://localhost:5050). Usa el correo `admin@example.org` y el valor de `PGADMIN_PASSWORD`. Registra un servidor desde **Servers → Register → Server**. En **General**, usa `PostgreSQL Docker`. En **Connection**, usa `db`, puerto `5432`, base `entorno`, usuario `proyecto` y `POSTGRES_PASSWORD`. Abre **Query Tool** en la base `entorno` y ejecuta esta consulta.

```sql
SELECT current_database() AS base, current_user AS usuario;
```

La salida esperada es una fila con `entorno` y `proyecto`. Puedes consultar los valores de `.env` en tu editor de Ubuntu.

### JupyterLab

Abre [JupyterLab](http://localhost:8888) e inicia sesión con `JUPYTER_TOKEN`. En la carpeta `work`, crea un notebook Python 3, ejecuta la celda con Mayús + Enter y guarda el archivo dentro de esa carpeta.

```python
print("JupyterLab funciona")
```

El texto debe aparecer debajo de la celda. Los notebooks de `work` quedan en el volumen.

## 5. Administrar y comprobar

| Comando | Uso y resultado |
|---|---|
| `docker ps` | Lista los contenedores activos. |
| `docker logs --tail=30 "$(docker compose ps -q api)"` | Muestra los últimos mensajes del contenedor de la API. |
| `docker exec -it "$(docker compose ps -q db)" psql -U proyecto -d entorno` | Abre una sesión SQL. Sal con `\q`. |
| `docker network ls` | Lista la red de Compose. |
| `docker volume ls` | Lista los tres volúmenes del proyecto. |
| `docker compose restart api` | Reinicia Express. Verifica después con la URL de estado. |
| `docker inspect "$(docker compose ps -q db)" --format '{{.State.Health.Status}}'` | Debe mostrar `healthy`. |
| `docker compose exec web wget -qO- http://api:3000/estado` | Comprueba que Nginx encuentre y consulte la API en la red interna. |
| `docker compose down` | Retira los contenedores sin borrar volúmenes. |
| `docker compose up -d` | Vuelve a crear los contenedores en segundo plano. |

Para comprobar persistencia, guarda un notebook de prueba en `work` y crea una tabla de prueba desde el editor SQL de pgAdmin.

```sql
CREATE TABLE IF NOT EXISTS prueba_persistencia (id integer PRIMARY KEY);
INSERT INTO prueba_persistencia VALUES (1) ON CONFLICT DO NOTHING;
```

Ejecuta `docker compose down` seguido de `docker compose up -d`. Confirma que el notebook siga en `work` y que `SELECT * FROM prueba_persistencia;` devuelva el valor 1.

## 6. Resolver errores comunes

- Si aparece `no configuration file provided`, vuelve a la carpeta que contiene `docker-compose.yml`.
- Si Docker devuelve `permission denied`, comprueba el grupo del socket con `ls -l /var/run/docker.sock` y tus grupos con `id -nG`. Si el socket pertenece a `docker` y tu usuario no está en ese grupo, usa `sudo usermod -aG docker "$(whoami)"` y abre una sesión nueva. El grupo `docker` concede acceso administrativo al motor.
- Si una descarga agota el tiempo de espera, reintenta por separado con `docker compose pull db`, `docker compose pull pgadmin` o `docker compose pull jupyter`. Retoma la construcción tras completar la descarga.
- Si un puerto está ocupado, cambia el puerto local en Compose y actualiza las URL afectadas en `web/index.html` y la documentación. Si aparece un error de autenticación PostgreSQL tras editar `.env`, usa la contraseña con la que se inicializó el volumen o actualízala en PostgreSQL.

## 7. Publicar en GitHub

Crea un repositorio vacío. Desde la raíz del proyecto, inicializa Git, confirma que `.env` quede ignorado y crea el commit. Reemplaza la URL del ejemplo si el repositorio se llama distinto.

```bash
git init -b main
git check-ignore .env
git add .
git status --short
git commit -m "Entrega laboratorio de contenedores"
git remote add origin git@github.com:mariavalentinaospina-crypto/entorno-contenedores.git
git push -u origin main
```

En GitHub, verifica que el README muestre sus imágenes y documente la instalación. Para la entrega académica, incluye el enlace del repositorio y carga la guía donde la solicite el docente.
