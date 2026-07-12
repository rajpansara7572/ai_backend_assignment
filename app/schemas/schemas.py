from pydantic import BaseModel, computed_field, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime

class DocumentNodeBase(BaseModel):
    content: str
    node_type: str
    parent_id: Optional[int] = None

class DocumentNodeResponse(DocumentNodeBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    # Enable Pydantic to read data directly from SQLAlchemy models (Pydantic V2)
    model_config = {"from_attributes": True}


class DocumentNodeDetailResponse(BaseModel):
    id: int
    node_type: str
    parent_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # We include content to compute heading and body, but we can also hide it if needed.
    # For now we'll keep it so Pydantic can read from SQLAlchemy, and then compute the derived fields.
    content: str
    
    @computed_field
    def heading(self) -> str:
        """Extracts the heading from the content."""
        parts = self.content.split("\n\n", 1)
        return parts[0]
        
    @computed_field
    def body(self) -> str:
        """Extracts the body text from the content, if any."""
        parts = self.content.split("\n\n", 1)
        return parts[1] if len(parts) > 1 else ""
        
    # Recursive response model: children are also of type DocumentNodeDetailResponse
    children: List['DocumentNodeDetailResponse'] = []
    
    model_config = {"from_attributes": True}

# Needed for self-referencing recursive types in Pydantic V2
DocumentNodeDetailResponse.model_rebuild()


class SelectionCreate(BaseModel):
    name: Optional[str] = Field(
        default="My Selection", 
        min_length=1, 
        max_length=100, 
        description="The custom name for this selection of nodes."
    )
    node_ids: List[int] = Field(
        ..., 
        min_length=1, 
        description="A list of at least one DocumentNode ID to be included in the selection."
    )

    @field_validator("node_ids")
    @classmethod
    def check_positive_ids(cls, v):
        if any(node_id <= 0 for node_id in v):
            raise ValueError("All node IDs must be positive integers.")
        return v

class SelectionResponse(BaseModel):
    id: int
    name: Optional[str] = None
    created_at: datetime
    
    model_config = {"from_attributes": True}


class SelectionDetailResponse(SelectionResponse):
    nodes: List[DocumentNodeResponse] = []


class GeneratedOutputResponse(BaseModel):
    """
    Response model for retrieving generated QA test cases from the NoSQL database.
    """
    selection_id: int
    node_ids: List[int]
    timestamp: datetime
    prompt: str
    generated_output: Dict[str, Any]
    
    model_config = {"from_attributes": True}
