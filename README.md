# Shortest Route to a Hospital: Dijkstra vs A*

This project compares two algorithms to find the nearest hospital from selected starting points using OSM (OpenStreetMap) road network data:

- Dijkstra
- A*

The application measures the following metrics:

- Calculated distance
- Number of visited nodes
- Runtime
- Peak memory usage

Distances are also validated using NetworkX shortest path calculations.

## Features

- Downloads the city road network with OSMnx (drive network)
- Fetches hospital POI data and maps hospitals to the nearest graph nodes
- Compares Dijkstra and A* results across multiple scenarios
- Measures runtime and memory performance

## Requirements

- Python 3.10+
- Internet connection (required to fetch OSM data)

Dependencies are listed in [requirements.txt](requirements.txt).

## Installation

pip install -r requirements.txt


## Run

Execute the following command:

python main.py

By default, the program runs for:

- Potsdam, Germany

It prints the nearest hospital and performance metrics for multiple starting scenarios.

## Example Output

For each scenario, you will see a block similar to this in the console:

- Nearest Hospital
- Calculated Distance
- Validation Distance (NetworkX)
- Nodes Checked
- Runtime
- Peak Memory Usage

## Notes

- The first run may take longer because data is downloaded.
- Results may vary over time as OSM/POI data changes.
- The A* heuristic is based on the haversine distance.
