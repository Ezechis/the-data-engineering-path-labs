# Ask the database something: bash sql.sh -c "SELECT ..."
docker compose exec -T db psql -X -U postgres -d naija "$@"
