import networkx as nx


class ERGraphBuilder:
    def __init__(self):
        self.graph = nx.DiGraph()

    def build(self, relationships):
        for rel in relationships:
            e1 = rel["entity_1"]
            e2 = rel["entity_2"]
            relation = rel["relationship"]

            # add nodes
            self.graph.add_node(e1, type="entity")
            self.graph.add_node(e2, type="entity")

            # add edge
            self.graph.add_edge(e1, e2, label=relation)

        return self.graph

    def display(self):
        print("\n--- Graph Edges ---")
        for u, v, data in self.graph.edges(data=True):
            print(f"{u} --{data['label']}--> {v}")