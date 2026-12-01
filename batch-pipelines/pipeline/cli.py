import logging

import typer

from pipeline.stages import crawl as crawl_stage
from pipeline.stages import embed as embed_stage
from pipeline.stages import geocode as geocode_stage
from pipeline.stages import gpu as gpu_stage
from pipeline.stages import load as load_stage
from pipeline.stages import pois as pois_stage
from pipeline.stages import sample as sample_stage
from pipeline.stages import visual as visual_stage

app = typer.Typer(no_args_is_help=True)


@app.callback()
def main() -> None:
    """BidRank pipeline."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")


@app.command()
def sample() -> None:
    """Draw the stratified sample of 100 properties and save it to sample/properties.csv."""
    sample_stage.run()


@app.command()
def load() -> None:
    """Upsert sample/properties.csv into the properties table."""
    load_stage.run()


@app.command()
def crawl(
    limit: int | None = typer.Option(None, help="Crawl at most this many properties."),
) -> None:
    """Crawl each property's CAIXA page and photo."""
    crawl_stage.run(limit)


@app.command()
def geocode() -> None:
    """Geocode properties with Nominatim (street, then neighborhood, then city)."""
    geocode_stage.run()


@app.command()
def pois() -> None:
    """Fetch nearby places from Overpass and link them to each property."""
    pois_stage.run()


@app.command()
def embed() -> None:
    """Embed each property's description with Ollama."""
    embed_stage.run()


@app.command()
def visual(
    limit: int | None = typer.Option(None, help="Score at most this many properties."),
) -> None:
    """Score each property photo with a local vision model."""
    visual_stage.run(limit)


@app.command()
def gpu() -> None:
    """Run the visual and embed stages on a GPU machine, or in a local simulation of one."""
    gpu_stage.run()
