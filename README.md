# Docker Lab · Laboratorio de contenedores

Entorno de desarrollo para Windows y Ubuntu en WSL2. Docker Compose integra Nginx, una API Express, PostgreSQL, pgAdmin, JupyterLab y un monitor de recursos con Flask. La portada presenta los servicios y el monitor muestra CPU, memoria, disco, procesos e hilos visibles dentro de su contenedor.

**Universidad del Valle · Sede Tuluá**

- Askar Patiño Juan Alejandro
- Lopez Gomez Jhoan Sebastian
- María Valentina Ospina Espinosa

## Arquitectura

```mermaid
flowchart LR
    B[Navegador] --> W[Nginx]
    W --> A[API Express]
    W --> M[Monitor Flask]
    B --> P[pgAdmin]
    B --> J[JupyterLab]
    A --> D[PostgreSQL]
    P --> D
```

Los servicios comparten la red `laboratorio`. Los volúmenes `postgres_data`, `pgadmin_data` y `notebooks` conservan datos, configuración y archivos guardados en `work`. PostgreSQL es accesible en la red de Compose mediante `db:5432`. Los puertos del navegador se publican en la interfaz local.

## Instalación

Necesitas Windows con Ubuntu en WSL2, Docker Desktop con integración para Ubuntu, Git y OpenSSL. Abre Docker Desktop y ejecuta los comandos desde Ubuntu en la raíz del proyecto. Si recibiste el ZIP, extráelo primero. Si el proyecto ya está publicado, copia la URL de clonación desde **Code** en GitHub, clónalo con `git clone URL_DEL_REPOSITORIO` y entra en `entorno-contenedores`.

```bash
git --version
docker version
docker compose version
bash crear-env.sh
docker compose config -q && docker compose up -d --build
docker compose ps
```

El script genera contraseñas y un token en `.env`. Si ya existe, conserva sus valores. Deben aparecer seis servicios en ejecución y la base de datos debe alcanzar el estado `healthy`.

| Servicio | Acceso y resultado esperado |
|---|---|
| Nginx | [Portada](http://localhost:8080) con los integrantes y accesos |
| Node.js | [API](http://localhost:8080/api/estado) con `"postgres":"OK"` y `"base":"entorno"` |
| Monitor | [Panel](http://localhost:8080/monitor/) con gráficas y selección de PID |
| pgAdmin | [Inicio de sesión](http://localhost:5050) con `PGADMIN_EMAIL` y `PGADMIN_PASSWORD` |
| JupyterLab | [Notebooks](http://localhost:8888) con `JUPYTER_TOKEN` |
| PostgreSQL | `db:5432` desde la red Docker |

Para el registro de PostgreSQL en pgAdmin usa host `db`, puerto `5432`, base `entorno`, usuario `proyecto` y `POSTGRES_PASSWORD`. La [guía técnica](GUIA.md) incluye las pruebas y la administración del entorno.

## Comandos de uso habitual

```bash
docker compose ps -a
docker compose logs --tail=30 api db
docker compose exec db psql -U proyecto -d entorno -c 'SELECT current_database(), current_user;'
docker network ls
docker volume ls
docker compose down
```

`docker compose down` retira los contenedores y conserva los volúmenes.

## Evidencias

| Prueba | Captura |
|---|---|
| Portada y lecturas | [Inicio](evidencias/inicio.png) |
| Integrantes y servicios | [Portada inferior](evidencias/servicios-integrantes.png) |
| CPU, memoria y disco | [Monitor](evidencias/monitor.png) |
| Procesos y conteo de hilos | [Tabla de procesos](evidencias/procesos.png) |
| Node.js conectado a PostgreSQL | [API JSON](evidencias/api.png) |
| Consulta de la base y el usuario | [pgAdmin](evidencias/pgadmin.png) |
| Notebook ejecutado | [JupyterLab](evidencias/jupyter.png) |
| Seis servicios activos | [Docker Compose](evidencias/servicios.png) |
| Persistencia de PostgreSQL tras recrear los contenedores | [Captura](evidencias/persistencia.png) |
![Monitor de recursos con tres gráficas](evidencias/monitor.png)
