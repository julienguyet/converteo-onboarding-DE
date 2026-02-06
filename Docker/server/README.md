To build Postgres container:

```
docker run --name postgres-db --network=weather \
-e POSTGRES_PASSWORD=mypassword \
-e POSTGRES_USER=myuser \
-e POSTGRES_DB=mydatabase \
-p 5432:5432 \
-v your/path/to/postgres-data:/var/lib/postgresql/data \
-d postgres:14.20 \
```
