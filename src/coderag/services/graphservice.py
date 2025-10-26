import json
import os
import networkx as nx
from networkx.readwrite import json_graph

from coderag.coderagconstants import BASE_GRAPH_DIR
from coderag.model.code_model import MethodContext
from coderag.services.embeddingservice import EmbeddingService


class GraphService:
    def __init__(self):
        pass

    def create_update_graph(self, reponame : str, classmethod_data : list[MethodContext]):
        # Implementation for creating a graph from data
        # Ensure base directory exists
        os.makedirs(BASE_GRAPH_DIR, exist_ok=True)
        graph_path = os.path.join(BASE_GRAPH_DIR, f"{reponame}.json")

        # If file doesn't exist, create an empty graph file so later reads succeed
        if not os.path.exists(graph_path) or os.path.getsize(graph_path) == 0:
            G = nx.DiGraph()
            # write an empty graph representation to the file so other tools can read it
            with open(graph_path, "w", encoding="utf-8") as f:
                json.dump(json_graph.node_link_data(G), f)
        else:
            with open(graph_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                G = json_graph.node_link_graph(data)
        for classmethod in classmethod_data:
            class_node = f"{reponame}.{classmethod.classname}"
            method_node = f"{reponame}.{class_node}.{classmethod.methodname}"

            G.add_node(class_node, type="class")
            G.add_node(method_node, type="method")
            attrs = G.nodes.get(method_node, {})
            attrs.update({"body":classmethod.body, "signature":classmethod.signature})
            G.add_edge(class_node, method_node, type="contains")
            for callee in classmethod.called_methods:
                callee_node = f"{callee}"  # may be resolved later
                G.add_node(callee_node, type="method")
                G.add_edge(method_node, callee_node, type="CALLS")
        data = json_graph.node_link_data(G)
        with open(graph_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def create_embeddings(self, reponame: str):
        graph_path = os.path.join(BASE_GRAPH_DIR, f"{reponame}.json")
        with open(graph_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            G = json_graph.node_link_graph(data)
            embeddingService = EmbeddingService()
            for node in G.nodes(data=True):
                if node[1]["type"] == "method":
                    embedding = embeddingService.createEmbedding(node[0], node[1])
                    embeddingService.saveEmbedding(embedding, "repo_name_placeholder")
        return G