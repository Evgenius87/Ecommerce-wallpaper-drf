#!/bin/sh


## To use the internal (in the Docker container) database, uncomment this code:--------------------------------
#CHECK_INTERVAL=5
#
## Wait for PostgreSQL to start
#while ! pg_isready -q -h db -p 5432 -U ${DB_USER}; do
#  echo "Postgres is unavailable - sleeping ${CHECK_INTERVAL} seconds..."
#  sleep ${CHECK_INTERVAL}
#done
#
#echo "Postgres is up - continuing..."
# ------------------------------------------------------------------------------------------------------------



# Run Django commands
python manage.py migrate
python manage.py createcachetable
python create_superuser.py
python manage.py runserver 0.0.0.0:8000
