"""
Load the knowledge graph into Neo4j Aura, query it with Cypher,
then pull it back into NetworkX for analysis + visualization.

Setup:
  1. Create a free instance at https://console.neo4j.io  (AuraDB Free)
  2. Copy .env.example to .env and paste your connection URI / password
  3. pip install -r requirements.txt
Run:  python kg_neo4j.py
"""
import os

import networkx as nx
from dotenv import load_dotenv
from neo4j import GraphDatabase

from data import ENTITIES, TRIPLES
from kg_networkx import analyze, visualize

load_dotenv()
URI = os.getenv("NEO4J_URI")            # e.g. neo4j+s://xxxxxxxx.databases.neo4j.io
USER = os.getenv("NEO4J_USERNAME", "neo4j")
PASSWORD = os.getenv("NEO4J_PASSWORD")
DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")


class KnowledgeGraph:
    def __init__(self, uri, user, password, database="neo4j"):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        self.driver.verify_connectivity()
        self.database = database
        print(f"Connected to Neo4j Aura: {uri}")

    def close(self):
        self.driver.close()

    def run(self, query, **params):
        records, _, _ = self.driver.execute_query(query, params, database_=self.database)
        return records

    # ---------- write ----------
    def clear(self):
        self.run("MATCH (n:Entity) DETACH DELETE n")

    def create_constraint(self):
        self.run("CREATE CONSTRAINT entity_name IF NOT EXISTS "
                 "FOR (e:Entity) REQUIRE e.name IS UNIQUE")

    def load(self, entities, triples):
        # Nodes: every node gets the generic :Entity label + its specific type label.
        # Labels and relationship types can't be query parameters, so we group by them.
        for label in set(entities.values()):
            names = [n for n, l in entities.items() if l == label]
            self.run(
                f"UNWIND $names AS name "
                f"MERGE (e:Entity {{name: name}}) SET e:{label}, e.type = $label",
                names=names, label=label,
            )
        for rel in set(r for _, r, _ in triples):
            pairs = [{"s": s, "o": o} for s, r, o in triples if r == rel]
            self.run(
                f"UNWIND $pairs AS p "
                f"MATCH (a:Entity {{name: p.s}}), (b:Entity {{name: p.o}}) "
                f"MERGE (a)-[:{rel}]->(b)",
                pairs=pairs,
            )
        print(f"Loaded {len(entities)} nodes and {len(triples)} relationships.")

    # ---------- read ----------
    def to_networkx(self) -> nx.MultiDiGraph:
        """Export the whole graph from Neo4j into a NetworkX MultiDiGraph."""
        G = nx.MultiDiGraph()
        for r in self.run("MATCH (n:Entity) RETURN n.name AS name, n.type AS label"):
            G.add_node(r["name"], label=r["label"])
        for r in self.run("MATCH (a:Entity)-[rel]->(b:Entity) "
                          "RETURN a.name AS s, type(rel) AS r, b.name AS o"):
            G.add_edge(r["s"], r["o"], relation=r["r"])
        return G


def demo_queries(kg: KnowledgeGraph):
    print("\n" + "=" * 60)
    print("CYPHER QUERIES ON AURA")
    print("=" * 60)

    print("\n1) Who leads which organization?")
    for r in kg.run("MATCH (p:Person)-[:CEO_OF]->(o:Organization) "
                    "RETURN p.name AS person, o.name AS org ORDER BY org"):
        print(f"   {r['person']} -> {r['org']}")

    print("\n2) Which products are LLMs, and who built them?")
    for r in kg.run("MATCH (o:Organization)-[:DEVELOPED]->(p:Product)"
                    "-[:IS_A]->(:Concept {name: 'Large Language Models'}) "
                    "RETURN o.name AS org, p.name AS product ORDER BY org"):
        print(f"   {r['product']} (by {r['org']})")

    print("\n3) Companies headquartered in San Francisco and their products")
    for r in kg.run("MATCH (l:Location {name: 'San Francisco'})<-[:HEADQUARTERED_IN]-(o)"
                    "-[:DEVELOPED]->(p) RETURN o.name AS org, collect(p.name) AS products"):
        print(f"   {r['org']}: {r['products']}")

    print("\n4) Shortest path: Ilya Sutskever -> AlphaFold")
    for r in kg.run("MATCH path = shortestPath((a:Entity {name: 'Ilya Sutskever'})"
                    "-[*..10]-(b:Entity {name: 'AlphaFold'})) "
                    "RETURN [n IN nodes(path) | n.name] AS nodes, "
                    "[rel IN relationships(path) | type(rel)] AS rels"):
        hops = [f"{n} -[{rel}]-" for n, rel in zip(r["nodes"], r["rels"])]
        print("   " + " ".join(hops) + " " + r["nodes"][-1])

    print("\n5) Most connected entities (degree)")
    for r in kg.run("MATCH (n:Entity) RETURN n.name AS name, COUNT { (n)--() } AS degree "
                    "ORDER BY degree DESC LIMIT 5"):
        print(f"   {r['name']:<25} {r['degree']}")


def main():
    if not URI or not PASSWORD:
        raise SystemExit("Set NEO4J_URI and NEO4J_PASSWORD in a .env file (see .env.example).")

    kg = KnowledgeGraph(URI, USER, PASSWORD, DATABASE)
    try:
        kg.clear()
        kg.create_constraint()
        kg.load(ENTITIES, TRIPLES)
        demo_queries(kg)

        # Round trip: Neo4j -> NetworkX for graph algorithms + a picture
        G = kg.to_networkx()
        print("\nPulled graph back from Aura into NetworkX.")
        analyze(G)
        visualize(G, out_file="kg_graph_from_aura.png", title="Knowledge Graph (from Neo4j Aura)")
    finally:
        kg.close()


if __name__ == "__main__":
    main()
