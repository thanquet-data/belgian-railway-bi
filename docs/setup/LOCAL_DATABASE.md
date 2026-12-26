# Local PostgreSQL lab

Run commands in PowerShell at the repository root with Docker Desktop running
Linux containers. Compose uses [official PostgreSQL 17](https://hub.docker.com/_/postgres),
service `db`, database `railway_bi` and schema `lab`. Initial setup creates
an empty schema. The [M2-D loader](LAB_DATA_LOAD.md) adds three tables separately.

## First start on a new machine

If you already have the local `.env` and volume, skip password generation.
For a fresh setup, [the template](../../.env.example) lists the required key.
Verify that Git ignores the file, then use the project's Python environment
to generate it without displaying the value. Exclusive mode prevents overwrites.

```powershell
git check-ignore -v .env
.\.venv\Scripts\python.exe -B -c "import secrets; open('.env','x',encoding='ascii').write('RAILWAY_DB_PASSWORD='+secrets.token_urlsafe(32)+'\n')"
docker compose config --quiet
docker compose pull db
```

Keep the password private. Avoid sharing expanded Compose configuration or
container environment output. A shell variable of the same name overrides
the file. The database password is set at initialization. Editing the file
alone does not rotate it on an existing volume.

## Start and check

```powershell
docker compose up -d --wait --wait-timeout 120 db
docker compose ps
docker compose port db 5432
```

Expect a healthy service and `127.0.0.1:5432`. If another service owns
the port, resolve the conflict before starting. The healthcheck tests
readiness with `pg_isready`. Verify authentication separately.

## Connect

Use the bundled psql client over TCP inside the container. Enter the local
password at the hidden prompt. No host PostgreSQL installation is needed.

```powershell
docker compose exec db psql -h 127.0.0.1 -U railway_admin -d railway_bi -W
```

Inside psql:

```sql
SELECT current_database(), current_user, current_setting('server_version');
SELECT oid, nspname FROM pg_namespace WHERE nspname = 'lab';
SELECT count(*) FROM information_schema.tables WHERE table_schema = 'lab';
```

Expect one schema and initially zero tables (three after M2-D). Use `\q` to exit. For a Windows
client use host `127.0.0.1`, port `5432`, database `railway_bi`, user
`railway_admin` and the same password. This bootstrap role is a local
superuser. Use schema-qualified names such as `lab.example` in later exercises.

## Stop and resume

```powershell
docker compose stop db
docker compose up -d --wait db
```

The named volume `belgian_railway_pg17_data` stores the PostgreSQL 17 data
directory at `/var/lib/postgresql/data`. Keep it across container replacements.
It is not a backup. The [initialization SQL](../../sql/init/01_lab.sql) is
mounted read-only and runs only on an empty data directory.

For a controlled recreation when no client is working, record the container
ID and schema OID, then compare them after the following commands. The
container ID should change while the volume, database and schema OID persist.

```powershell
docker compose ps -q db
docker compose up -d --force-recreate --wait --wait-timeout 120 db
docker compose ps -q db
```
