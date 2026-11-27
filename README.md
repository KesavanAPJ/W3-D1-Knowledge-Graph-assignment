# Simple Knowledge Graph — Neo4j Aura + NetworkX

A small knowledge graph about the AI industry (people, companies, products, concepts, places).

- **NetworkX** builds the graph in memory, runs graph algorithms (centrality, PageRank, shortest path, communities) and draws it.
- **Neo4j Aura** (cloud) stores the graph and answers **Cypher** queries.
- The graph goes both ways: Python → Aura, then Aura → NetworkX for analysis.

```
data.py  ──►  kg_networkx.py  (local: build, analyze, draw → kg_graph.png)
   │
   └────►  kg_neo4j.py  ──►  Neo4j Aura (MERGE nodes/rels, Cypher queries)
                              │
                              └──► back to NetworkX → kg_graph_from_aura.png
```

## Files

| File | Purpose |
|---|---|
| `data.py` | Entities (name → type) and triples `(subject, RELATION, object)` |
| `kg_networkx.py` | Builds a `MultiDiGraph`, prints analytics, saves `kg_graph.png` |
| `kg_neo4j.py` | Loads data into Aura, runs 5 Cypher queries, exports back to NetworkX |
| `.env.example` | Template for Aura credentials |

## Setup

```powershell
pip install -r requirements.txt
```

1. Go to https://console.neo4j.io and create a free **AuraDB Free** instance.
2. Save the credentials it shows (URI + password).
3. Copy `.env.example` to `.env` and fill in `NEO4J_URI` and `NEO4J_PASSWORD`.

## Run

Local only (no database needed):

```powershell
python kg_networkx.py
```

With Neo4j Aura:

```powershell
python kg_neo4j.py
```

## Example Cypher (try in Aura's Query tab)

```cypher
// See the whole graph
MATCH (n)-[r]->(m) RETURN n, r, m;

// Everything about Anthropic
MATCH (a:Entity {name: 'Anthropic'})-[r]-(x) RETURN a, r, x;

// Which LLMs exist, and who built them?
MATCH (o:Organization)-[:DEVELOPED]->(p:Product)-[:IS_A]->(:Concept {name:'Large Language Models'})
RETURN o.name, p.name;
```

## Extend it

Add entities to `ENTITIES` and facts to `TRIPLES` in `data.py`, then re-run. `kg_neo4j.py` clears and reloads the `:Entity` nodes on every run, so it's safe to run repeatedly.
