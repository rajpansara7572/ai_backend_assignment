from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from app.db.database import Base

class DocumentNode(Base):
    """
    Represents a single node (like a header or paragraph) in a hierarchical markdown document.
    """
    __tablename__ = "document_nodes"

    # Unique identifier for the node
    id = Column(Integer, primary_key=True, index=True)
    
    # The actual markdown content or text of this node
    content = Column(Text, nullable=False)
    
    # The type of the node, e.g., 'header', 'paragraph', 'list_item'
    node_type = Column(String, index=True)
    
    # Self-referential foreign key to represent the hierarchical parent of this node
    parent_id = Column(Integer, ForeignKey("document_nodes.id"), nullable=True)
    
    # Timestamp for when the node was created
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Timestamp for when the node was last updated
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationship to access the children nodes of this node
    children = relationship("DocumentNode", back_populates="parent", cascade="all, delete-orphan")
    
    # Relationship to access the parent node
    parent = relationship("DocumentNode", back_populates="children", remote_side=[id])

    # Relationship to link DocumentNode to selections that include this node
    selections = relationship("SelectionNode", back_populates="node")


class Selection(Base):
    """
    Represents a group of selected DocumentNodes (e.g., a specific subset of the document highlighted or chosen by a user).
    """
    __tablename__ = "selections"

    # Unique identifier for the selection
    id = Column(Integer, primary_key=True, index=True)
    
    # A name or description for this selection
    name = Column(String, index=True)
    
    # Timestamp for when the selection was created
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationship to the intermediate table linking Selection to DocumentNode
    selection_nodes = relationship("SelectionNode", back_populates="selection", cascade="all, delete-orphan")


class SelectionNode(Base):
    """
    An association table/model to map Selections to DocumentNodes.
    This enables a many-to-many relationship between Selections and DocumentNodes.
    """
    __tablename__ = "selection_nodes"

    # Unique identifier for this mapping entry
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key referencing the Selection
    selection_id = Column(Integer, ForeignKey("selections.id"), nullable=False)
    
    # Foreign key referencing the DocumentNode included in the selection
    node_id = Column(Integer, ForeignKey("document_nodes.id"), nullable=False)

    # Optional ordering index to maintain the order of nodes within a selection
    order_index = Column(Integer, default=0)

    # Relationship back to the parent Selection
    selection = relationship("Selection", back_populates="selection_nodes")
    
    # Relationship back to the referenced DocumentNode
    node = relationship("DocumentNode", back_populates="selections")
