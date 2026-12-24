# What is docker:
Think of Docker as a tool that allows you to run software inside isolated environments called containers.

## Important Terms:
- Image: A blueprint containing everything needed to run an application.
- Container: A running instance created from that image.

### Example:
postgres:18 (Image)
       |
       | docker run
       v
PostgreSQL Container
       |
       v
Running PostgreSQL server

# What is docker compose:
Docker Compose allows you to define multiple services in one **YAML file** and manage them together.

### Example:
```yaml
services:
  db: 
    image: postgres:18
  ports:
    - "5432:5432"
  volume:
    - postgres_data:/var/lib/postgresql
  web:
    build: .
```

**db**:
- service name is important bcz other containers can use it to communicate

**ports**: 5432:5432
- HOST_PORT:CONTAIER_PORT
- Your computer listens on port 5432.
- Traffic is forwarded to port 5432 inside the PostgreSQL container.

**Volume**: (mount point)
- Imagine you store 100 records in your PostgreSQL database.
- Now you stop and delete your container.
- What happens to your data?
- Without persistent storage, deleting the container can delete the data stored inside it.
- Docker volumes solve this problem.
- They allow data to persist independently of the container.


| Service | Responsibility |
|---------|----------------|
| db |Runs PostgreSQL |
|web |Runs your Django application|


## Commands:

```bash
-- To start services
docker compose up --flag --service  
-- Run only db service in -d (detached session) docker compose up -d db 

-- To stop services
docker compose down
```

## Conclusion: 
Think of Docker as the tool that runs containers and Docker Compose as the tool that manages multiple containers for your project.

## Everyday docker commands

```bash
# shut down all services
docker compose down

# also delete volumes associated with the services
docker compose down -v

# get logs from container apps
docker compose logs -f web
docker compose logs -f db
```
