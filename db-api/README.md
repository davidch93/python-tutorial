# Python DB API Tutorial
The Python standard for database interfaces is the Python DB-API. Most Python database interfaces adhere to this standard.

`trino-connection.py` connects to Trino with the [`trino`](https://pypi.org/project/trino/) client and lists the tables.

## Start a Trino server locally
```sh
docker run --rm -d --name trino -p 8080:8080 trinodb/trino
```
Wait until `docker logs trino` prints `SERVER STARTED`. Stop it with `docker stop trino`.

## Run the script
```sh
pip install -r requirements.txt
TRINO_CATALOG=tpch TRINO_SCHEMA=tiny python db-api/trino-connection.py
```
The script connects to `localhost:8080`. Trino needs a catalog and schema for `show tables`; they are only set when
`TRINO_CATALOG` and `TRINO_SCHEMA` are given.
