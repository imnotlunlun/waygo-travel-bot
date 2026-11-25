# WAYGO — Smart Walking Travel Planner

## Project Overview

WAYGO is an independently developed travel planning
system that helps users discover attractions and
optimize walking itineraries through LINE Bot.

The project focuses on urban walking trips in
Taipei and New Taipei City, Taiwan.

WAYGO combines geographic data, pedestrian routing,
route optimization algorithms, and interactive
map visualization to simplify travel planning.

## Project Objectives

- Simplify urban travel planning.
- Help users discover local attractions.
- Reduce unnecessary walking time.
- Generate efficient POI visiting orders.
- Present travel information through LINE Bot.
- Provide an interactive itinerary map.

## Core Features

### Implemented Features

- LINE Rich Menu and Flex Messages.
- Trip creation and selection.
- Selected POI management.
- Location-based POI exploration.
- POI category filtering.
- Paginated POI recommendations.
- Recommended landmarks.
- PostgreSQL POI storage.
- Walking route optimization.
- Interactive Leaflet map.
- Signed itinerary map access links.

### Planned Features

- Flexible starting and ending points.
- Walking time and distance for each route segment.
- Estimated POI visit duration.
- Total estimated trip duration.
- Actual walking route geometry visualization.
- POI opening hours information.
- Expanded Taipei and New Taipei POI coverage.
- Controlled algorithm performance evaluation.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | Flask |
| Database | PostgreSQL |
| User Interface | LINE Messaging API |
| POI Data | OpenStreetMap |
| Data Collection | Overpass API |
| Routing Engine | Valhalla |
| Map Visualization | Leaflet |
| Frontend | HTML, CSS, JavaScript |
| Version Control | Git and GitHub |
| Development Tunnel | ngrok |

## System Architecture

LINE Bot
    |
Flask Webhook
    |
Business Logic and Services
    |
PostgreSQL + Valhalla
    |
WAYGO Route Optimization
    |
LINE Results + Leaflet Map

Valhalla calculates walking route information
between locations.

WAYGO determines the visiting order of the
selected POIs using its Python algorithms.

## Route Optimization

The project contains two optimization approaches:

### Nearest-Neighbor Algorithm

- Selects the nearest unvisited POI.
- Uses walking time as the selection criterion.
- Provides a baseline optimization approach.
- Does not guarantee global optimality.

### Exhaustive Search

- Evaluates permitted visiting orders.
- Calculates total walking time for each order.
- Selects the minimum-cost visiting order.
- Suitable for small-scale itineraries.

The current implementation uses a fixed starting
point and an open ending point.

Flexible starting and ending points are planned.

## Project Structure

```text
waygo_travel_bot/
├── backend/
│   ├── algorithms/
│   ├── api/
│   ├── config/
│   ├── line_ui/
│   ├── providers/
│   ├── repositories/
│   └── services/
├── frontend/
│   ├── templates/
│   │   └── map.html
│   └── static/
│       ├── css/
│       │   └── map.css
│       └── js/
│           └── map.js
├── data/
│   └── raw/
├── scripts/
│   ├── import_pois.py
│   └── update_poi_categories.py
├── tests/
│   ├── test_database.py
│   ├── test_exact_route.py
│   ├── test_itinerary_planning.py
│   ├── test_route_optimizer.py
│   └── test_trip_route_data.py
├── docs/
│   ├── development_log.md
│   ├── technical_decisions.md
│   ├── problems_and_solutions.md
│   ├── testing_results.md
│   └── algorithm_evaluation.md
├── .gitignore
├── requirements.txt
├── README.md
└── run.py
```

## Environment Setup

### 1. Prerequisites

- Python
- PostgreSQL
- LINE Developers account
- LINE Messaging API channel
- ngrok
- Git

An existing WAYGO PostgreSQL database with the
required schema and POI records is also needed.

### 2. Create a Virtual Environment

```powershell
python -m venv .venv
```

### 3. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a .env file in the project root.

```env
DATABASE_URL=your_database_connection_string
LINE_CHANNEL_ACCESS_TOKEN=your_channel_access_token
LINE_CHANNEL_SECRET=your_channel_secret
MAP_LINK_SECRET_KEY=your_map_link_secret
WAYGO_PUBLIC_BASE_URL=your_public_https_url
```

Generate a secure map link secret if needed:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Never commit the .env file or real credentials
to GitHub.

## Running the Application

### Step 1 - Start PostgreSQL

Ensure that the PostgreSQL service is running.

### Step 2 - Start Flask

In the first terminal:

```powershell
python run.py
```

The local application runs on port 5000.

### Step 3 - Start ngrok

In a separate terminal:

```powershell
ngrok http 5000
```

Use the configured ngrok domain if applicable.

### Step 4 - Configure the Public URL

Set WAYGO_PUBLIC_BASE_URL in the .env file
to the active public HTTPS URL.

Restart Flask after changing environment variables.

### Step 5 - Configure LINE Webhook

Set the webhook URL in LINE Developers:

```text
https://your-public-domain/callback
```

Enable the webhook and verify the connection.

### Step 6 - Test the LINE Bot

Open the WAYGO LINE Bot and test its main functions.

## Testing

Run test commands from the project root.

### Database Connectivity

```powershell
python -m tests.test_database
```

### Trip POI Inspection

```powershell
python -m tests.test_trip_route_data
```

### Greedy Route Optimization

```powershell
python -m tests.test_route_optimizer
```

### Exact Route Optimization

```powershell
python -m tests.test_exact_route
```

### Itinerary Planning

```powershell
python -m tests.test_itinerary_planning
```

Some tests require valid database records and
access to the external routing service.

## Recorded Development Results

Previously verified POI database count:

542 POIs.

Recommended landmarks:

10 landmarks.

Greedy route test:

| Metric | Result |
|---|---:|
| Selected POIs | 4 |
| Total walking time | 31.9 minutes |
| Total walking distance | 2.38 km |

These results represent functional development
tests, not a controlled algorithm benchmark.

## Current Limitations

- POI coverage is currently concentrated in Tamsui.
- The current optimizer uses a fixed starting point.
- The itinerary planning service limits selected POIs.
- Map lines currently represent straight-line guides.
- Opening hours may be incomplete.
- Pedestrian accessibility requires further validation.
- Routing depends on external service availability.
- Full post-refactoring regression testing is pending.

## Documentation

Additional technical documentation is available
in the docs directory.

- [Development Log](docs/development_log.md)
- [Technical Decisions](docs/technical_decisions.md)
- [Problems and Solutions](docs/problems_and_solutions.md)
- [Testing Results](docs/testing_results.md)
- [Algorithm Evaluation](docs/algorithm_evaluation.md)

## Data Attribution

Geographic data is sourced from OpenStreetMap.

© OpenStreetMap contributors.

https://www.openstreetmap.org/copyright

Walking route information is provided by Valhalla.

## Development Status

WAYGO is currently under active development.

This repository represents an independent
development version of the travel planning project.