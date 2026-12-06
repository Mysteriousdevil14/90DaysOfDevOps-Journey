# Day 32 – Docker Volumes & Networking

**Topics:** Docker Volumes, Bind Mounts, Bridge Networking, Custom Networks  
**Goal:** Understand data persistence and container-to-container communication.

---

## Table of Contents

1. [Task 1 – Understanding Data Persistence](#task-1--understanding-data-persistence)
2. [Task 2 – Docker Named Volumes](#task-2--docker-named-volumes)
3. [Task 3 – Docker Bind Mounts](#task-3--docker-bind-mounts)
4. [Task 4 – Docker Networking Basics](#task-4--docker-networking-basics)
5. [Task 5 – Custom Bridge Network](#task-5--custom-bridge-network)
6. [Task 6 – Database and App Networking](#task-6--database-and-app-networking)
7. [Important Docker Commands](#important-docker-commands)
8. [Key Learnings](#key-learnings)

---

## Task 1 – Understanding Data Persistence

### Objective
Understand what happens to database data when a Docker container is deleted without using a volume.

### Step 1: Run PostgreSQL Container

```bash
docker run -d \
  --name postgres-temp \
  -e POSTGRES_PASSWORD=admin123 \
  -e POSTGRES_USER=devops \
  -e POSTGRES_DB=devopsdb \
  postgres:16
```

### Step 2: Access PostgreSQL

```bash
docker exec -it postgres-temp psql -U devops -d devopsdb
```

### Step 3: Create Table and Insert Data

```sql
CREATE TABLE students (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50)
);

INSERT INTO students (name)
VALUES ('Jay'), ('Rahul'), ('Amit');

SELECT * FROM students;
```

### Step 4: Stop and Remove Container

```bash
docker stop postgres-temp
docker rm postgres-temp
```

### Step 5: Run a New Container

```bash
docker run -d \
  --name postgres-new \
  -e POSTGRES_PASSWORD=admin123 \
  -e POSTGRES_USER=devops \
  -e POSTGRES_DB=devopsdb \
  postgres:16
```

### Step 6: Verify Data

```bash
docker exec -it postgres-new psql -U devops -d devopsdb
```

```sql
SELECT * FROM students;
```

**Observation:**

The previous database table was not available because the old container's writable layer was deleted.

**Conclusion:** Container writable-layer data is not persistent after container removal.

---

## Task 2 – Docker Named Volumes

### Objective
Learn how Docker volumes preserve database data even after container removal.

### Step 1: Create a Named Volume

```bash
docker volume create postgres-data
```

### Step 2: List Volumes

```bash
docker volume ls
```

### Step 3: Inspect Volume

```bash
docker volume inspect postgres-data
```

### Step 4: Run PostgreSQL with Volume

```bash
docker run -d \
  --name postgres-volume \
  -e POSTGRES_PASSWORD=admin123 \
  -e POSTGRES_USER=devops \
  -e POSTGRES_DB=devopsdb \
  -v postgres-data:/var/lib/postgresql/data \
  postgres:16
```

### Step 5: Insert Data

```bash
docker exec -it postgres-volume psql -U devops -d devopsdb
```

```sql
CREATE TABLE employees (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50)
);

INSERT INTO employees (name)
VALUES ('Jay'), ('DevOps'), ('Docker');

SELECT * FROM employees;
```

### Step 6: Remove Container

```bash
docker stop postgres-volume
docker rm postgres-volume
```

### Step 7: Create a New Container Using the Same Volume

```bash
docker run -d \
  --name postgres-volume-new \
  -e POSTGRES_PASSWORD=admin123 \
  -e POSTGRES_USER=devops \
  -e POSTGRES_DB=devopsdb \
  -v postgres-data:/var/lib/postgresql/data \
  postgres:16
```

### Step 8: Verify Persistent Data

```bash
docker exec -it postgres-volume-new psql -U devops -d devopsdb
```

```sql
SELECT * FROM employees;
```

**Observation:**

The previously inserted records were still available after removing the old container.

**Conclusion:** Named volumes provide persistent storage independent of a container's lifecycle.

---

## Task 3 – Docker Bind Mounts

### Objective
Connect a host machine directory directly to a container directory.

### Step 1: Create Project Directory

```bash
mkdir bind-mount-demo
cd bind-mount-demo
```

### Step 2: Create HTML File

```bash
nano index.html
```

Add the following HTML:

```html
<!DOCTYPE html>
<html>
<head>
    <title>Docker Bind Mount</title>
</head>
<body>
    <h1>Hello from Docker Bind Mount!</h1>
    <p>Day 32 - Learning Docker Volumes.</p>
</body>
</html>
```

### Step 3: Run Nginx Container with Bind Mount

```bash
docker run -d \
  --name nginx-bind \
  -p 8080:80 \
  -v "$(pwd)":/usr/share/nginx/html \
  nginx:alpine
```

### Step 4: Access Website

Open the browser:

```text
http://localhost:8080
```

### Step 5: Modify Host HTML File

```bash
nano index.html
```

Update the heading:

```html
<h1>Updated from Host Machine!</h1>
```

Refresh the browser.

**Observation:**

Changes made to the host HTML file were immediately reflected in the Nginx container.

**Conclusion:** Bind mounts are useful for development because host files can be modified without rebuilding the image.

### Named Volume vs Bind Mount

| Named Volume | Bind Mount |
|---|---|
| Managed by Docker | Managed through host filesystem |
| Good for persistent database data | Good for application development |
| Uses Docker volume commands | Uses host directory paths |
| Docker manages storage location | User specifies host path |

---

## Task 4 – Docker Networking Basics

### Objective
Understand Docker's default bridge network and container communication.

### Step 1: List Docker Networks

```bash
docker network ls
```

### Step 2: Inspect Default Bridge

```bash
docker network inspect bridge
```

### Step 3: Run Two Containers on Default Bridge

```bash
docker run -dit --name container1 ubuntu sleep infinity

docker run -dit --name container2 ubuntu sleep infinity
```

### Step 4: Install Ping Utility

```bash
docker exec container1 apt-get update

docker exec container1 apt-get install -y iputils-ping

docker exec container2 apt-get update

docker exec container2 apt-get install -y iputils-ping
```

### Step 5: Test Communication Using Container Name

```bash
docker exec container1 ping -c 4 container2
```

**Expected:** Name-based communication generally fails on the default bridge because it does not provide the same automatic container-name DNS resolution as user-defined bridge networks.

### Step 6: Find Container IP

```bash
docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' container2
```

Use the returned IP:

```bash
docker exec container1 ping -c 4 <CONTAINER2_IP>
```

**Expected:** IP-based communication should work.

**Conclusion:** Containers on the default bridge can communicate using IP addresses, but automatic container-name resolution is not provided.

---

## Task 5 – Custom Bridge Network

### Objective
Create a custom bridge network and enable name-based container communication.

### Step 1: Create Custom Network

```bash
docker network create my-app-net
```

### Step 2: Verify Network

```bash
docker network ls
```

### Step 3: Run Containers on Custom Network

```bash
docker run -dit \
  --name app1 \
  --network my-app-net \
  ubuntu sleep infinity
```

```bash
docker run -dit \
  --name app2 \
  --network my-app-net \
  ubuntu sleep infinity
```

### Step 4: Install Ping Utility

```bash
docker exec app1 apt-get update

docker exec app1 apt-get install -y iputils-ping
```

### Step 5: Test Name-Based Communication

```bash
docker exec app1 ping -c 4 app2
```

**Expected:** Successful ping responses from app2.

### Step 6: Inspect Custom Network

```bash
docker network inspect my-app-net
```

**Observation:**

Containers connected to a user-defined bridge network can discover each other through Docker's embedded DNS using container names.

**Conclusion:** Custom bridge networks provide better isolation and convenient container-name-based communication.

---

## Task 6 – Database and App Networking

### Objective
Connect a database container and an application container through a custom Docker network while keeping database data persistent.

### Step 1: Create Network

```bash
docker network create app-database-net
```

### Step 2: Create Database Volume

```bash
docker volume create app-db-data
```

### Step 3: Run PostgreSQL Container

```bash
docker run -d \
  --name app-database \
  --network app-database-net \
  -e POSTGRES_USER=devops \
  -e POSTGRES_PASSWORD=admin123 \
  -e POSTGRES_DB=appdb \
  -v app-db-data:/var/lib/postgresql/data \
  postgres:16
```

### Step 4: Run Application/Test Container

```bash
docker run -dit \
  --name app-container \
  --network app-database-net \
  ubuntu sleep infinity
```

### Step 5: Install PostgreSQL Client

```bash
docker exec app-container apt-get update

docker exec app-container apt-get install -y postgresql-client
```

### Step 6: Test Database Connectivity

```bash
docker exec app-container \
  psql -h app-database \
  -U devops \
  -d appdb
```

Enter the database password when prompted:

```text
admin123
```

Run:

```sql
SELECT version();
```

**Expected:** PostgreSQL version information should appear.

**Observation:**

The application container successfully connected to PostgreSQL using the database container name.

**Conclusion:** Containers on the same custom network can communicate using container names. The named volume keeps database files persistent.

---

## Important Docker Commands

### Volume Commands

```bash
docker volume create my-volume
docker volume ls
docker volume inspect my-volume
docker volume rm my-volume
```

### Network Commands

```bash
docker network ls
docker network create my-network
docker network inspect my-network
docker network rm my-network
```

### Container Commands

```bash
docker ps
docker ps -a
docker stop container-name
docker rm container-name
docker logs container-name
docker inspect container-name
```

### Bind Mount Example

```bash
docker run -d \
  -p 8080:80 \
  -v "$(pwd)":/usr/share/nginx/html \
  nginx:alpine
```

---

## Key Learnings

1. Containers are ephemeral, and their writable-layer data is lost when they are removed.
2. Docker named volumes provide persistent storage.
3. Bind mounts connect host directories directly to containers.
4. Default bridge networking supports IP-based communication but not automatic container-name DNS discovery.
5. Custom bridge networks provide automatic DNS-based container discovery.
6. Database and application containers can communicate through a shared custom network.
7. Volumes and networking are essential for production-ready Docker deployments.

