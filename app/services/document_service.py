from sqlalchemy.orm import Session
from app.models.models import DocumentNode
from app.services.markdown_parser import ParsedMarkdownNode
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

def save_markdown_tree(db: Session, parsed_nodes: List[ParsedMarkdownNode]):
    """
    Saves a list of root parsed markdown nodes to the SQLite database.
    This triggers a recursive save that preserves parent-child relationships.
    """
    logger.info(f"Saving markdown tree with {len(parsed_nodes)} root nodes to SQLite.")
    for parsed_node in parsed_nodes:
        _save_node_recursive(db, parsed_node, parent_id=None)
    
    # Commit all changes after the entire tree is processed
    db.commit()

def _save_node_recursive(db: Session, parsed_node: ParsedMarkdownNode, parent_id: Optional[int]):
    """
    Recursively saves a node and its children.
    Prevents duplicate insertions by checking if the exact node already exists under the same parent.
    """
    # 1. Format the data to match the DocumentNode DB schema
    node_type_str = f"header_{parsed_node.level}"
    
    # Store both heading and body text inside the content column
    body = parsed_node.get_clean_body()
    content_str = parsed_node.heading
    if body:
        content_str += f"\n\n{body}"

    # 2. Prevent duplicate insertions
    # Query to see if a node with the same content, type, and parent already exists
    existing_node = db.query(DocumentNode).filter(
        DocumentNode.content == content_str,
        DocumentNode.node_type == node_type_str,
        DocumentNode.parent_id == parent_id
    ).first()

    if existing_node:
        db_node = existing_node
    else:
        # 3. Insert root / node
        db_node = DocumentNode(
            content=content_str,
            node_type=node_type_str,
            parent_id=parent_id
        )
        db.add(db_node)
        
        # Flush to generate the db_node.id immediately, which is required for inserting children
        db.flush()

    # 4. Insert children recursively
    for child_node in parsed_node.children:
        _save_node_recursive(db, child_node, parent_id=db_node.id)
