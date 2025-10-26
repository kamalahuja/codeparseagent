from typing import List, Optional, Tuple
from pydantic import BaseModel, Field


class Parameter(BaseModel):
    """Represents a parameter as (type, name)."""
    type: str
    name: str


class MethodContext(BaseModel):
    """Model for the extracted method/context chunk.

    Fields mirror what CodeChunkerService produces:
    - class: optional parent class name
    - name: method name or identifier
    - signature: method signature string
    - return_type: optional return type string
    - parameters: list of Parameter tuples
    - body: source code body for the method
    - called_methods: list of identifiers called within the method
    - file: optional file path where this method came from
    - id: unique id for the chunk (e.g. path:index)
    """

    classname: Optional[str] 
    methodname: Optional[str]
    signature: Optional[str]
    return_type: Optional[str] = None
    parameters: List[Parameter] = []
    body: Optional[str] = None
    called_methods: List[str] = []
    file: Optional[str] = None
    id: Optional[str] = None

    class Config:
        allow_population_by_field_name = True
        schema_extra = {
            "example": {
                "class": "MyClass",
                "name": "DoStuff",
                "signature": "public void DoStuff(int x)",
                "return_type": "void",
                "parameters": [{"type": "int", "name": "x"}],
                "body": "{ /* ... */ }",
                "called_methods": ["Helper"],
                "file": "src/MyClass.cs",
                "id": "src/MyClass.cs:0",
            }
        }


class CodeChunk(BaseModel):
    """A small wrapper to represent a chunk in the codebase (alias for MethodContext)."""
    chunk: MethodContext
