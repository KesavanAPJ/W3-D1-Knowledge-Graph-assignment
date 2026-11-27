"""
Build, analyze and visualize the knowledge graph locally with NetworkX.
Works offline - no Neo4j needed.

Run:  python kg_networkx.py
"""
import matplotlib

matplotlib.use("Agg")  # save to file, no GUI window required
import matplotlib.pyplot as plt
import networkx as nx

from data import ENTITIES, TRIPLES

LABEL_COLORS = {
    "Person": "#4e79a7",
    "Organization": "#f28e2b",
    "Product": "#59a14f",
    "Concept": "#b07aa1",
    "Location": "#9c755f",
}


def build_graph(entities=ENTITIES, triples=TRIPLES) -> nx.MultiDiGraph:
    """Create a directed multigraph: nodes carry a 'label', edges carry a 'relation'."""
    G = nx.MultiDiGraph()
    for name, label in entities.items():
        G.add_node(name, label=label)
    for subj, rel, obj in triples:
        G.add_edge(subj, obj, relation=rel)
    return G


def analyze(G: nx.MultiDiGraph) -> None:
    print("=" * 60)
    print("KNOWLEDGE GRAPH SUMMARY")
    print("=" * 60)
    print(f"Nodes: {G.number_of_nodes()}   Edges: {G.number_of_edges()}")

    # Node counts per label
    counts = {}
    for _, data in G.nodes(data=True):
        counts[data["label"]] = counts.get(data["label"], 0) + 1
    print("Node types:", counts)

    # Centrality on the undirected simple view
    U = nx.Graph(G)
    print("\nTop 5 by degree centrality:")
    for node, score in sorted(nx.degree_centrality(U).items(), key=lambda x: -x[1])[:5]:
        print(f"  {node:<25} {score:.3f}")

    print("\nTop 5 by PageRank (directed):")
    for node, score in sorted(nx.pagerank(nx.DiGraph(G)).items(), key=lambda x: -x[1])[:5]:
        print(f"  {node:<25} {score:.3f}")

    print("\nTop 5 by betweenness (bridges between topics):")
    for node, score in sorted(nx.betweenness_centrality(U).items(), key=lambda x: -x[1])[:5]:
        print(f"  {node:<25} {score:.3f}")

    # Shortest path = "how is A connected to B?"
    src, dst = "Ilya Sutskever", "AlphaFold"
    path = nx.shortest_path(U, src, dst)
    print(f"\nHow is '{src}' connected to '{dst}'?")
    explain_path(G, path)

    # Communities
    communities = nx.community.greedy_modularity_communities(U)
    print(f"\nCommunities found: {len(communities)}")
    for i, c in enumerate(communities, 1):
        print(f"  {i}. {sorted(c)}")

    # Simple neighbourhood query
    who = "Anthropic"
    print(f"\nFacts about '{who}':")
    for _, obj, d in G.out_edges(who, data=True):
        print(f"  {who} -[{d['relation']}]-> {obj}")
    for subj, _, d in G.in_edges(who, data=True):
        print(f"  {subj} -[{d['relation']}]-> {who}")


def explain_path(G: nx.MultiDiGraph, path: list) -> None:
    """Print each hop with its relation (in whichever direction the edge exists)."""
    for a, b in zip(path, path[1:]):
        if G.has_edge(a, b):
            rel = next(iter(G[a][b].values()))["relation"]
            print(f"  {a} -[{rel}]-> {b}")
        else:
            rel = next(iter(G[b][a].values()))["relation"]
            print(f"  {a} <-[{rel}]- {b}")


def visualize(G: nx.MultiDiGraph, out_file: str = "kg_graph.png", title: str = "AI Industry Knowledge Graph") -> None:
    plt.figure(figsize=(16, 11))
    pos = nx.kamada_kawai_layout(nx.Graph(G))  # spreads connected nodes evenly
    colors = [LABEL_COLORS.get(G.nodes[n].get("label"), "#cccccc") for n in G.nodes]

    nx.draw_networkx_nodes(G, pos, node_color=colors, node_size=1800, alpha=0.9)
    nx.draw_networkx_labels(G, pos, font_size=8, font_weight="bold")
    nx.draw_networkx_edges(G, pos, arrows=True, arrowsize=15, edge_color="#888888",
                           connectionstyle="arc3,rad=0.08", node_size=1800)
    edge_labels = {(u, v): d["relation"] for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=6, font_color="#c0392b")

    for label, color in LABEL_COLORS.items():
        plt.scatter([], [], c=color, s=150, label=label)
    plt.legend(loc="upper left", fontsize=10)
    plt.title(title, fontsize=16)
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(out_file, dpi=150)
    plt.close()
    print(f"\nGraph image saved to {out_file}")


if __name__ == "__main__":
    graph = build_graph()
    analyze(graph)
    visualize(graph)
