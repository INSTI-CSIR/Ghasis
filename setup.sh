#!/bin/bash

set -e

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
    apt-transport-https

echo "========================================="
echo "Installing PostgreSQL + PostGIS"
echo "========================================="
sudo apt install -y \
    postgresql \
    postgresql-contrib \
    postgis \
    postgresql-postgis

sudo systemctl enable postgresql
sudo systemctl start postgresql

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

echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc

export PATH="$HOME/.local/bin:$PATH"

echo "========================================="
echo "Versions"
echo "========================================="

echo ""
echo "PostgreSQL:"
psql --version

echo ""
echo "PostGIS:"
postgis_version=$(sudo -u postgres psql -tAc "SELECT version();" 2>/dev/null || true)
echo "$postgis_version"

echo ""
echo "Node:"
node --version

echo ""
echo "NPM:"
npm --version

echo ""
echo "Yarn:"
yarn --version

echo ""
echo "uv:"
uv --version

echo ""
echo "========================================="
echo "Installation complete"
echo "========================================="
