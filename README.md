# 🎬 Movie Social Graph with Neo4j

A graph database project that models movies, actors, directors, and their relationships using Neo4j and Cypher queries.

## 📋 Project Structure

```
├── data/                   # Dataset files
├── src/                    # Python source code
│   ├── __init__.py
│   ├── database/          # Database connection and setup
│   ├── models/            # Data models
│   ├── queries/           # Cypher queries
│   └── utils/             # Utility functions
├── notebooks/             # Jupyter notebooks for exploration
├── config/                # Configuration files
├── requirements.txt       # Python dependencies
├── setup.py              # Project setup
└── README.md             # This file
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Neo4j Database (local installation or Neo4j Aura cloud)
- pip package manager

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd Movie-Social-Graph-with-Neo4j
```

2. Create a virtual environment:
```bash
python -m venv movie_graph_env
source movie_graph_env/bin/activate  # On Windows: movie_graph_env\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Usage

1. **Data Loading**: Run the data import script to load movie data into Neo4j
2. **Exploration**: Use Jupyter notebooks to explore the graph
3. **Queries**: Execute various Cypher queries to analyze relationships

## 📊 Graph Model

- **Nodes**: Movie, Person, Genre
- **Relationships**:
  - `(:Person)-[:ACTED_IN]->(:Movie)`
  - `(:Person)-[:DIRECTED]->(:Movie)`
  - `(:Movie)-[:HAS_GENRE]->(:Genre)`