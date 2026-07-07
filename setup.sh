#!/usr/bin/env bash
#
# GhaSIS - Ghana Soil Information System Setup Script
#
# This script installs prerequisites, configures the database,
# applies the ISO 28258 schema, restores the data dump, and
# installs Python ETL dependencies.
#
# Usage:
#   chmod +x setup.sh
#   ./setup.sh                # interactive
#   ./setup.sh --non-interactive  # use defaults from .env.dist / env vars
#
# Environment variables (all optional):
#   PGUSER, PGPASSWORD, PGHOST, PGPORT, PGDATABASE
#   SKIP_DB_CREATE=1   # skip database creation if already exists
#   SKIP_DUMP=1        # skip data dump restore
#   SKIP_ETL_DEPS=1    # skip Python ETL dependency install
#

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# ──────────────────────────────────────────────
# Configuration defaults
# ──────────────────────────────────────────────
DB_USER="${PGUSER:-ghasis}"
DB_PASS="${PGPASSWORD:-ghasis}"
DB_HOST="${PGHOST:-localhost}"
DB_PORT="${PGPORT:-5432}"
DB_NAME="${PGDATABASE:-ghasis}"
DB_SHADOW="ghasis_shadow"
DUMP_FILE="db_dump/dump_march_2026.backup"

# ──────────────────────────────────────────────
# Color helpers
# ──────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; CYAN='\033[0;36m'; NC='\033[0m'
info()  { echo -e "${CYAN}[INFO]${NC}  $*"; }
ok()    { echo -e "${GREEN}[OK]${NC}    $*"; }
warn()  { echo -e "${YELLOW}[WARN]${NC}  $*"; }
err()   { echo -e "${RED}[ERROR]${NC} $*" >&2; }

# ──────────────────────────────────────────────
# Helper functions
# ──────────────────────────────────────────────
die() { err "$@"; exit 1; }

check_cmd() {
    if ! command -v "$1" &>/dev/null; then
        err "$1 is not installed."
        case "$1" in
            psql|pg_restore|pg_config)
                echo "  Install PostgreSQL (including client tools):"
                echo "    Ubuntu/Debian: sudo apt install postgresql postgresql-client"
                echo "    Fedora:        sudo dnf install postgresql-server postgresql-contrib"
                echo "    macOS:         brew install postgresql"
                echo "    Arch:          sudo pacman -S postgresql"
                ;;
            node|npm)
                echo "  Install Node.js 18+: https://nodejs.org/"
                echo "    Ubuntu/Debian: sudo apt install nodejs npm"
                echo "    macOS:         brew install node"
                echo "    Or use nvm:    https://github.com/nvm-sh/nvm"
                ;;
            yarn)
                echo "  Install Yarn via npm: npm install -g yarn"
                echo "    Or enable corepack: corepack enable && corepack prepare yarn@stable --activate"
                ;;
            python3)
                echo "  Install Python 3.10+: https://python.org/"
                echo "    Ubuntu/Debian: sudo apt install python3 python3-pip"
                echo "    macOS:         brew install python"
                ;;
            uv)
                echo "  Install uv: curl -LsSf https://astral.sh/uv/install.sh | sh"
                echo "    Or: pip install uv"
                ;;
        esac
        return 1
    fi
    return 0
}

yes_no() {
    local prompt="$1" default="${2:-y}"
    local yn
    if [[ "$NON_INTERACTIVE" == "1" ]]; then
        [[ "$default" == "y" ]] && return 0 || return 1
    fi
    read -rp "$prompt [${default^^}/n] " yn
    yn="${yn:-$default}"
    [[ "${yn,,}" == "y" || "${yn,,}" == "yes" ]]
}

pg_query() {
    PGPASSWORD="$DB_PASS" psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$1" -Atc "$2" 2>/dev/null
}

pg_quiet() {
    PGPASSWORD="$DB_PASS" psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$1" -qc "$2" 2>/dev/null
}

# ──────────────────────────────────────────────
# Parse flags
# ──────────────────────────────────────────────
NON_INTERACTIVE=0
for arg in "$@"; do
    case "$arg" in
        --non-interactive|--noninteractive|-y) NON_INTERACTIVE=1 ;;
        --help|-h)
            echo "Usage: $0 [--non-interactive]"
            exit 0
            ;;
    esac
done

# ──────────────────────────────────────────────
# 1. Prerequisite checks
# ──────────────────────────────────────────────
echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║   GhaSIS - Setup Script                      ║"
echo "║   Ghana Soil Information System              ║"
echo "╚══════════════════════════════════════════════╝"
echo ""

MISSING=0
info "Checking prerequisites..."

for cmd in psql pg_restore pg_config node npm python3 uv; do
    check_cmd "$cmd" || MISSING=1
done

# Yarn can be checked separately (npm fallback available)
if ! command -v yarn &>/dev/null; then
    check_cmd yarn || MISSING=1
    if command -v npm &>/dev/null; then
        info "yarn not found, but npm is available."
        info "The script can install yarn via: npm install -g yarn"
    fi
fi

if [[ "$MISSING" == "1" ]]; then
    echo ""
    die "Install missing prerequisites above and re-run this script."
fi

ok "All core prerequisites found."

# ──────────────────────────────────────────────
# 2. Configure database connection
# ──────────────────────────────────────────────
echo ""
echo "── Database Configuration ──────────────────────"
echo ""

if [[ "$NON_INTERACTIVE" != "1" ]]; then
    read -rp "Database host     [${DB_HOST}]: " input; DB_HOST="${input:-$DB_HOST}"
    read -rp "Database port     [${DB_PORT}]: " input; DB_PORT="${input:-$DB_PORT}"
    read -rp "Database name     [${DB_NAME}]: " input; DB_NAME="${input:-$DB_NAME}"
    read -rp "Database user     [${DB_USER}]: " input; DB_USER="${input:-$DB_USER}"
    read -rsp "Database password [${DB_PASS}]: " input; echo ""; DB_PASS="${input:-$DB_PASS}"
fi

info "Connection: postgres://${DB_USER}:****@${DB_HOST}:${DB_PORT}/${DB_NAME}"

# ──────────────────────────────────────────────
# 3. Create .env file
# ──────────────────────────────────────────────
echo ""
echo "── Environment File ────────────────────────────"
echo ""

if [[ -f .env ]]; then
    warn ".env already exists. Overwrite?"
    if yes_no "Overwrite .env?" n; then
        cat > .env <<ENVEOF
ROOT_DATABASE_URL=postgres://${DB_USER}:${DB_PASS}@${DB_HOST}:${DB_PORT}/postgres
DATABASE_URL=postgres://${DB_USER}:${DB_PASS}@${DB_HOST}:${DB_PORT}/${DB_NAME}
SHADOW_DATABASE_URL=postgres://${DB_USER}:${DB_PASS}@${DB_HOST}:${DB_PORT}/${DB_SHADOW}
ENVEOF
        ok ".env written."
    fi
else
    cat > .env <<ENVEOF
ROOT_DATABASE_URL=postgres://${DB_USER}:${DB_PASS}@${DB_HOST}:${DB_PORT}/postgres
DATABASE_URL=postgres://${DB_USER}:${DB_PASS}@${DB_HOST}:${DB_PORT}/${DB_NAME}
SHADOW_DATABASE_URL=postgres://${DB_USER}:${DB_PASS}@${DB_HOST}:${DB_PORT}/${DB_SHADOW}
ENVEOF
    ok ".env created."
fi

# ──────────────────────────────────────────────
# 4. Database setup
# ──────────────────────────────────────────────
echo ""
echo "── Database Setup ──────────────────────────────"
echo ""

if [[ "${SKIP_DB_CREATE:-0}" != "1" ]]; then
    info "Testing connection to PostgreSQL at ${DB_HOST}:${DB_PORT}..."
    if ! PGPASSWORD="$DB_PASS" psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d postgres -c "SELECT 1" &>/dev/null; then
        warn "Cannot connect to PostgreSQL. Attempting to start/init if running locally..."
        if [[ "$DB_HOST" == "localhost" || "$DB_HOST" == "127.0.0.1" ]]; then
            # Attempt to start PG if running locally and not started
            if command -v pg_ctlcluster &>/dev/null; then
                sudo pg_ctlcluster 16 main start 2>/dev/null || true
            elif command -v pg_ctl &>/dev/null; then
                pg_ctl start -D /var/lib/postgresql/data 2>/dev/null || true
            elif command -v systemctl &>/dev/null; then
                sudo systemctl start postgresql 2>/dev/null || true
            fi
            sleep 2
            if ! PGPASSWORD="$DB_PASS" psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d postgres -c "SELECT 1" &>/dev/null; then
                die "Cannot connect to PostgreSQL. Please start the service and try again."
            fi
        else
            die "Cannot connect to PostgreSQL at ${DB_HOST}:${DB_PORT}."
        fi
    fi
    ok "PostgreSQL is reachable."

    # Check/install PostGIS extension
    info "Checking PostGIS availability..."
    EXT_CHECK=$(PGPASSWORD="$DB_PASS" psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d postgres -Atc \
        "SELECT COUNT(*) FROM pg_available_extensions WHERE name = 'postgis';" 2>/dev/null || echo "0")
    if [[ "$EXT_CHECK" == "0" ]]; then
        die "PostGIS extension is not available in this PostgreSQL instance."
    fi
    ok "PostGIS is available."

    # Set up yarn
    info "Setting up Yarn..."
    if command -v corepack &>/dev/null; then
        corepack enable 2>/dev/null || true
        corepack prepare yarn@stable --activate 2>/dev/null || true
    elif ! command -v yarn &>/dev/null; then
        info "Installing yarn via npm..."
        npm install -g yarn
    fi
    ok "Yarn ready ($(yarn --version))."

    # Install graphile-migrate (yarn zero-install, but ensure deps)
    info "Installing Node.js dependencies..."
    yarn install 2>/dev/null || true
    ok "Node.js dependencies ready."

    # Initialize database with graphile-migrate
    info "Running graphile-migrate reset (this creates the database and applies ISO 28258 schema)..."
    export ROOT_DATABASE_URL="postgres://${DB_USER}:${DB_PASS}@${DB_HOST}:${DB_PORT}/postgres"
    export DATABASE_URL="postgres://${DB_USER}:${DB_PASS}@${DB_HOST}:${DB_PORT}/${DB_NAME}"
    export SHADOW_DATABASE_URL="postgres://${DB_USER}:${DB_PASS}@${DB_HOST}:${DB_PORT}/${DB_SHADOW}"

    yarn gm reset --erase
    ok "Database schema applied successfully."
fi

# ──────────────────────────────────────────────
# 5. Restore data dump
# ──────────────────────────────────────────────
echo ""
echo "── Data Dump Restore ───────────────────────────"
echo ""

if [[ -f "$DUMP_FILE" && "${SKIP_DUMP:-0}" != "1" ]]; then
    info "Found dump: ${DUMP_FILE} ($(du -h "$DUMP_FILE" | cut -f1))"
    if yes_no "Restore data dump into ${DB_NAME}?" y; then
        info "Restoring... (this may take a while)"
        PGPASSWORD="$DB_PASS" pg_restore -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" \
            -d "$DB_NAME" --clean --if-exists --no-owner --verbose \
            "$DUMP_FILE" 2>&1 | tail -5
        ok "Data dump restored."
    fi
else
    if [[ "${SKIP_DUMP:-0}" == "1" ]]; then
        info "Skipping data dump restore (SKIP_DUMP=1)."
    else
        warn "No dump file found at ${DUMP_FILE}. Skipping restore."
    fi
fi

# ──────────────────────────────────────────────
# 6. Apply manual migrations (optional)
# ──────────────────────────────────────────────
echo ""
echo "── Manual Migrations ───────────────────────────"
echo ""

SPECTRAL_SQL="migrations/manual/spectral_extension/spectral_extension.sql"
if [[ -f "$SPECTRAL_SQL" ]]; then
    if yes_no "Apply spectral extension (optional, for spectral data support)?" n; then
        PGPASSWORD="$DB_PASS" psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" \
            -d "$DB_NAME" -f "$SPECTRAL_SQL"
        ok "Spectral extension applied."
    fi
fi

# ──────────────────────────────────────────────
# 7. Install Python ETL dependencies
# ──────────────────────────────────────────────
echo ""
echo "── Python ETL Dependencies ─────────────────────"
echo ""

if [[ "${SKIP_ETL_DEPS:-0}" != "1" ]]; then
    if [[ -d etl ]]; then
        info "Installing Python dependencies with uv..."
        (cd etl && uv sync)
        ok "Python ETL dependencies installed."
    else
        warn "etl/ directory not found. Skipping."
    fi
fi

# ──────────────────────────────────────────────
# 8. Summary
# ──────────────────────────────────────────────
echo ""
echo "╔══════════════════════════════════════════════╗"
echo "║   Setup Complete                             ║"
echo "╚══════════════════════════════════════════════╝"
echo ""
echo "  Database: postgres://${DB_USER}:****@${DB_HOST}:${DB_PORT}/${DB_NAME}"
echo "  .env:     ${SCRIPT_DIR}/.env"
echo ""

echo "  Quick commands:"
echo "    Apply migrations:  yarn gm migrate"
echo "    Run ETL (CLI):     cd etl && uv run python etl_bulk.py -u ${DB_USER} -d ${DB_NAME} -H ${DB_HOST} -p **** -F field.csv -C chem.csv"
echo "    Run ETL (web UI):  cd etl && uv run etl-ui"
echo ""

# Remind to source .env if using graphile-migrate commands directly
info "Remember: graphile-migrate reads DATABASE_URL from .env."
info "You can also: export \$(grep -v '^#' .env | xargs)"
