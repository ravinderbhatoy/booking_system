## PostgreSQL needs three important things when initializing a database:


| Variable | Meaning|
|-------------|--------------|
|POSTGRES_DB| Database name|
|POSTGRES_USER|Database username|
|POSTGRES_PASSWORD|Database password|


**Instead of hardcoding these values in your Compose file, we're reading them from a .env file.**
