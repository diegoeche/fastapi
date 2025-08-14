#!/bin/bash

set -e

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<EOF
CREATE DATABASE app_test;
GRANT ALL PRIVILEGES ON DATABASE app_test TO "$POSTGRES_USER";
EOF