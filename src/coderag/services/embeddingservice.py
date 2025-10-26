import json
import os
import faiss
from sentence_transformers import SentenceTransformer
import numpy as np
from networkx.readwrite import json_graph

from coderag.coderagconstants import BASE_VECTOR_DIR
from coderag.services.graphservice import BASE_GRAPH_DIR



class EmbeddingService:
    def __init__(self):
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        #self.codedbindex = faiss.read_index("code_db.faiss")
        

    def createEmbedding(self, node_id, node_data):
        parts = []

        if "type" in node_data:
            parts.append(f"Type: {node_data['type']}")
        if "body" in node_data:
            parts.append(f"Body: {node_data['body']}")
        if "signature" in node_data:
            parts.append(f"Signature: {node_data['signature']}")
       
        text = "\n".join(parts)
        return self.model.encode(f"Node: {node_id}\n{text}", convert_to_numpy=True,  normalize_embeddings=True)
    
    
    def parseGraphAndCreateEmbeddings(self, repo_name):
         repo_dir = f"{BASE_GRAPH_DIR}/{repo_name}.json"
         with open(repo_dir, "r", encoding="utf-8") as f:
            data = json.load(f)
            G = json_graph.node_link_graph(data)
            embeddings = []
            docs = []
            for node in G.nodes(data=True):
                if node[1]["type"] == "method":
                    embedding = self.createEmbedding(node[0], node[1])
                    embeddings.append(embedding)
                    docs.append({
                        "id": node[0],
                        "body": node[1].get("body", ""),
                        "signature": node[1].get("signature", "")
                    })
            
            embeddings_array = np.array(embeddings).astype('float32')
            self.saveEmbedding(embeddings_array, repo_name, docs)

    def saveEmbedding(self, embeddings, repo_name, docs=None):
        repo_dir = os.path.join(BASE_VECTOR_DIR, repo_name)
        os.makedirs(repo_dir, exist_ok=True)

       # Create FAISS index
        dim = embeddings.shape[1]
        index = faiss.IndexFlatIP(dim)
        index.add(embeddings)

        # Save FAISS + metadata
        faiss.write_index(index, os.path.join(repo_dir, "index.faiss"))
        with open(os.path.join(repo_dir, "metadata.json"), "w") as f:
            json.dump(docs, f, indent=2)

    
    '''
    {
  "name": "UserService",
  "type": "class",
  "namespace": "MyApp.Services",
  "methods": ["RegisterUser", "LoginUser"],
  "description": "Handles user registration and authentication",
  "comments": "Implements IAuthService",
  "dependencies": ["DatabaseHelper", "EmailService"]
}


    if "type" in node_data:
        parts.append(f"Type: {node_data['type']}")
    if "namespace" in node_data:
        parts.append(f"Namespace: {node_data['namespace']}")
    if "description" in node_data:
        parts.append(f"Description: {node_data['description']}")
    if "methods" in node_data:
        parts.append(f"Methods: {', '.join(node_data['methods'])}")
    if "comments" in node_data:
        parts.append(f"Comments: {node_data['comments']}")
    if "dependencies" in node_data:
        parts.append(f"Depends on: {', '.join(node_data['dependencies'])}")'''