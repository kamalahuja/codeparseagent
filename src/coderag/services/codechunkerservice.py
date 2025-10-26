# Use Pydantic models for structured output
from tree_sitter import Language, Parser
import tree_sitter_c_sharp as tscsharp
from coderag.model.code_model import MethodContext, Parameter
# Load the compiled C# language
import os

class CodeChunkerService:
    def __init__(self, chunk_size=1024):
        self.chunk_size = chunk_size
        # Initialize parser once and attempt to set C# language.
        self.parser = None
        self.language = None
        try:
            # Create parser instance
            
            # get_language may return a Language or require a compiled path depending on environment
            try:
                self.language = Language(tscsharp.language())
                self.parser = Parser(self.language)
            except TypeError as e:
                # Some versions expect a path to a compiled shared library. Try loading from typical location.
                # Leave language as None if not found; callers will skip parsing gracefully.
                self.language = None
        except Exception:
            # If parser can't be created, ensure attributes exist and parsing will be skipped.
            self.parser = None
            self.language = None

    def extract_methods_with_context(self, code) -> list[MethodContext]:
        tree = self.parser.parse(bytes(code, "utf8"))
        root = tree.root_node
        results = []
        self.traverse(root,code, results)
        return results
    def traverse(self, node, code, results, parent_class=None):
        print(f"************Visiting node: {node.type} ")
        if node.type == "class_declaration":
            class_name = self.get_identifier(node, code)
            for child in node.children:
                self.traverse(child, code, results, class_name)

        elif node.type == "method_declaration" or node.type == "local_function_statement":
            params = self.extract_parameters(node, code)
            method_obj = MethodContext(
                classname=parent_class,
                methodname=self.get_identifier(node, code),
                signature=code[node.start_byte:node.end_byte].split("{")[0].strip(),
                return_type=self.extract_return_type(node, code),
                parameters=params,
                body=self.get_body(node, code),
                called_methods=self.extract_called_methods(node, code),
            )
            results.append(method_obj)

        else:
            for child in node.children:
                self.traverse(child, code, results,parent_class)
    def chunk_codebase(self, base_path: str) -> list[MethodContext]:
        
        all_chunks = []
        for root, _, files in os.walk(base_path):
            for f in files:
                if f.endswith("Program.cs"):
                    path = os.path.join(root, f)
                    try:
                        with open(path, encoding="utf8", errors="ignore") as fh:
                            code = fh.read()
                            all_chunks = self.extract_methods_with_context(code)
                            # attach file and id to each MethodContext and collect
                            for idx, chunk in enumerate(all_chunks):
                                chunk.file = path
                                chunk.id = f"{path}:{idx}"
                    except Exception:
                        continue
        return all_chunks
    
    def extract_return_type(self, node, code):
        for child in node.children:
            if child.type == "predefined_type" or child.type == "identifier":
                return code[child.start_byte:child.end_byte]
        return None

    def extract_parameters(self, node, code):
        params: list[Parameter] = []
        for child in node.children:
            if child.type == "parameter_list":
                for param in child.children:
                    if param.type == "parameter":
                        parts = [code[c.start_byte:c.end_byte] for c in param.children if c.type != ","]
                        if len(parts) >= 2:
                            # parts[0] is type, parts[1] is name
                            params.append(Parameter(type=parts[0], name=parts[1]))
        return params

    def extract_called_methods(self, node, code):
        """Find all method calls inside this node."""
        calls = []
        for child in node.children:
            if child.type == "invocation_expression":
                for grand in child.children:
                    if grand.type == "identifier":
                        calls.append(code[grand.start_byte:grand.end_byte])
        return calls
    def get_identifier(self, node, code):
        for child in node.children:
            if child.type == "identifier":
                return code[child.start_byte:child.end_byte]
        return None

    def get_body(self, node, code):
        for child in node.children:
            if child.type == "block":
                return code[child.start_byte:child.end_byte]
        return None