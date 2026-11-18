from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import get_pool, close_pool
from app.routes import sites, plots, specimens, results, projects, properties, organisations, exports, analysis


@asynccontextmanager
async def lifespan(app: FastAPI):
    await get_pool()
    yield
    await close_pool()


app = FastAPI(
    title="GhaSIS API",
    description="REST API for the Ghana Soil Information System (ISO 28258)",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sites.router)
app.include_router(plots.router)
app.include_router(specimens.router)
app.include_router(results.router)
app.include_router(projects.router)
app.include_router(properties.router)
app.include_router(organisations.router)
app.include_router(exports.router)
app.include_router(analysis.router)


@app.get("/")
async def root():
    return {
        "name": "GhaSIS API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": [
            "/projects",
            "/sites",
            "/plots",
            "/specimens",
            "/results/phys-chem",
            "/properties/phys-chem",
            "/properties/procedures",
            "/properties/units",
            "/organisations",
            "/organisations/individuals",
            "/exports/sites",
            "/exports/results",
            "/exports/specimens",
            "/exports/plots",
            "/exports/geojson",
            "/analysis/fertility-sites",
            "/analysis/stats",
            "/analysis/correlation",
            "/analysis/descriptive",
            "/analysis/soil-types",
        ],
    }
