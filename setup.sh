#!/bin/bash

set -e

DB_NAME="ghasis"
DB_USER="ghasis"
DB_PASSWORD="ghasis"

echo "========================================="
echo "Updating system"
echo "========================================="
sudo apt update
sudo apt upgrade -y

echo "========================================="
echo "Installing dependencies"
echo "========================================="
sudo apt install -y \
    curl \
    wget \
    gnupg \
    ca-certificates \
    software-properties-common \
    build-essential \
    apt-transport-https \
    lsb-release

echo "========================================="
echo "Adding PostgreSQL Repository"
echo "========================================="

curl -fsSL https://www.postgresql.org/media/keys/ACCC4CF8.asc \
    | sudo gpg --dearmor -o /usr/share/keyrings/postgresql.gpg

echo "deb [signed-by=/usr/share/keyrings/postgresql.gpg] http://apt.postgresql.org/pub/repos/apt $(lsb_release -cs)-pgdg main" \
    | sudo tee /etc/apt/sources.list.d/pgdg.list >/dev/null

sudo apt update

echo "========================================="
echo "Installing PostgreSQL 17 + PostGIS"
echo "========================================="

sudo apt install -y \
    postgresql-17 \
    postgresql-client-17 \
    postgresql-contrib \
    postgresql-17-postgis-3 \
    postgresql-17-postgis-3-scripts \
    postgresql-17-pgrouting \
    postgresql-server-dev-17 \
    libpq-dev

sudo systemctl enable postgresql
sudo systemctl start postgresql

echo "========================================="
echo "Creating PostgreSQL user and database"
echo "========================================="

# Create role if it doesn't exist
sudo -u postgres psql <<EOF
DO \$\$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_roles WHERE rolname = '${DB_USER}'
   ) THEN
      CREATE ROLE ${DB_USER}
      LOGIN
      PASSWORD '${DB_PASSWORD}';
   END IF;
END
\$\$;
EOF

# Create database if it doesn't exist
sudo -u postgres psql -tc "SELECT 1 FROM pg_database WHERE datname='${DB_NAME}'" | grep -q 1 || \
sudo -u postgres createdb -O ${DB_USER} ${DB_NAME}

echo "========================================="
echo "Installing PostGIS extensions"
echo "========================================="

sudo -u postgres psql -d ${DB_NAME} <<EOF
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;
CREATE EXTENSION IF NOT EXISTS fuzzystrmatch;
CREATE EXTENSION IF NOT EXISTS postgis_tiger_geocoder;
CREATE EXTENSION IF NOT EXISTS pgrouting;
ALTER DATABASE ${DB_NAME} OWNER TO ${DB_USER};
GRANT ALL PRIVILEGES ON DATABASE ${DB_NAME} TO ${DB_USER};
EOF

echo "========================================="
echo "Installing Node.js (LTS)"
echo "========================================="

curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -
sudo apt install -y nodejs

echo "========================================="
echo "Installing Yarn"
echo "========================================="

sudo npm install -g yarn

echo "========================================="
echo "Installing uv"
echo "========================================="

curl -LsSf https://astral.sh/uv/install.sh | sh

if ! grep -q 'HOME/.local/bin' ~/.bashrc; then
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
fi

export PATH="$HOME/.local/bin:$PATH"

echo "========================================="
echo "Versions"
echo "========================================="

echo
echo "PostgreSQL:"
psql --version

echo
echo "PostGIS:"
sudo -u postgres psql -d ${DB_NAME} -c "SELECT PostGIS_Full_Version();"

echo
echo "pgRouting:"
sudo -u postgres psql -d ${DB_NAME} -c "SELECT pgr_version();"

echo
echo "Node:"
node --version

echo
echo "NPM:"
npm --version

echo
echo "Yarn:"
yarn --version

echo
echo "uv:"
uv --version

echo
echo "========================================="
echo "Database Information"
echo "========================================="
echo "Database : ${DB_NAME}"
echo "Username : ${DB_USER}"
echo "Password : ${DB_PASSWORD}"
echo "Host     : localhost"
echo "Port     : 5432"

echo
echo "========================================="
echo "Installation complete"
echo "========================================="
