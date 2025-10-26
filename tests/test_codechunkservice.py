import unittest
from coderag.services.codechunkerservice import CodeChunkerService
from coderag.services.graphservice import GraphService
from coderag.services.embeddingservice import EmbeddingService


class TestCodeChunkerService(unittest.TestCase):
    def test_chunk_code(self):
        codechunker = CodeChunkerService(2048)
        base_path = "D:\\workspace\\coderag\\HelloWorld"
        chunks = codechunker.chunk_codebase(base_path)
        graphservice = GraphService()
        graphservice.create_update_graph("HelloWorld", chunks)
        embeddingservice = EmbeddingService()
        embeddingservice.parseGraphAndCreateEmbeddings("HelloWorld")
        assert len(chunks) > 0
    