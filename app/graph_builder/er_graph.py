import networkx as nx


class ERGraphBuilder:
    def __init__(self):
        self.graph = nx.MultiDiGraph()

    def build(self, relationships):
        for rel in relationships:
            e1 = rel.get("source") or rel.get("entity_1")
            e2 = rel.get("target") or rel.get("entity_2")
            relation = rel.get("name") or rel.get("relationship")

            if not e1 or not e2 or not relation:
                continue

            self.graph.add_node(e1, type="entity")
            self.graph.add_node(e2, type="entity")
            self.graph.add_edge(
                e1,
                e2,
                key=relation,
                label=relation,
                cardinality=rel.get("cardinality", "unknown"),
                strength=rel.get("strength", "unknown"),
                confidence=rel.get("confidence", 0.0),
                evidence=rel.get("evidence", []),
                text_span=rel.get("text_span"),
            )

        return self.graph

    def display(self):
        print("\n--- Graph Edges ---")
        for u, v, _key, data in self.graph.edges(keys=True, data=True):
            print(
                f"{u} --{data['label']} "
                f"[{data.get('cardinality', 'unknown')}, {data.get('strength', 'unknown')}, "
                f"{data.get('confidence', 0.0)}]--> {v}"
            )
