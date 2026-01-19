import networkx as nx
from typing import List, Tuple, Any

class GraphService:
    def __init__(self):
        self.graph = nx.DiGraph()

    def add_entity(self, entity_id: str, attributes: dict = None):
        """Add a node to the graph representing an entity."""
        self.graph.add_node(entity_id, **(attributes or {}))

    def add_relationship(self, source: str, target: str, relation_type: str, attributes: dict = None):
        """Add an edge representing a relationship."""
        self.graph.add_edge(source, target, relation=relation_type, **(attributes or {}))

    def get_neighbors(self, entity_id: str) -> List[Tuple[str, dict]]:
        """Get direct neighbors and relationship types."""
        if entity_id not in self.graph:
            return []
        
        neighbors = []
        for neighbor in self.graph.neighbors(entity_id):
            edge_data = self.graph.get_edge_data(entity_id, neighbor)
            neighbors.append((neighbor, edge_data))
        return neighbors

    def find_path(self, start: str, end: str) -> List[str]:
        """Find the shortest path between two entities."""
        try:
            return nx.shortest_path(self.graph, start, end)
        except nx.NetworkXNoPath:
            return []

graph_service = GraphService()
