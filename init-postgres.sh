#!/bin/bash
set -e

# Remove any existing scram-sha-256 entry and add md5 authentication for all hosts
sed -i '/host all all all scram-sha-256/d' /var/lib/postgresql/data/pg_hba.conf
echo "host all all all md5" >> /var/lib/postgresql/data/pg_hba.conf

# Set password encryption to md5 and create password with md5 hash
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    SET password_encryption = 'md5';
    ALTER USER postgres WITH PASSWORD 'password';
EOSQL
