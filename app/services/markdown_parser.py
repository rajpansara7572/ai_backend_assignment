import re
import logging
from typing import List, Optional, Tuple

logger = logging.getLogger(__name__)

class ParsedMarkdownNode:
    """
    Represents a parsed node from a Markdown document.
    """
    def __init__(self, heading: str, level: int):
        self.heading = heading
        self.level = level
        self.body_text = ""
        self.children: List['ParsedMarkdownNode'] = []
        # Parent reference helps build the tree, but we won't serialize it directly to avoid circular references
        self.parent: Optional['ParsedMarkdownNode'] = None

    def add_child(self, child_node: 'ParsedMarkdownNode'):
        """Adds a child node and establishes the parent-child relationship."""
        self.children.append(child_node)
        child_node.parent = self

    def get_clean_body(self) -> str:
        """Returns the body text cleaned of excess whitespace."""
        return self.body_text.strip()

    def to_dict(self) -> dict:
        """Converts the node and its children into a dictionary for easy serialization."""
        return {
            "heading": self.heading,
            "level": self.level,
            "body_text": self.get_clean_body(),
            "children": [child.to_dict() for child in self.children]
        }

# ---------------------------------------------------------
# Helper Functions
# ---------------------------------------------------------

def is_image(line: str) -> bool:
    """
    Checks if a markdown line represents an image.
    Format: ![alt text](url)
    """
    return line.startswith('![') and '](' in line


def is_table_row(line: str) -> bool:
    """
    Checks if a markdown line represents a table row.
    Format: | column | column |
    """
    return line.startswith('|') and line.endswith('|')


def parse_heading(line: str) -> Optional[Tuple[int, str]]:
    """
    Checks if a line is a markdown heading.
    If it is, returns a tuple of (level, heading_text).
    Otherwise, returns None.
    """
    heading_pattern = re.compile(r'^(#{1,6})\s+(.*)')
    match = heading_pattern.match(line)
    if match:
        level = len(match.group(1))
        heading_text = match.group(2).strip()
        return level, heading_text
    return None


def attach_node_to_hierarchy(
    new_node: ParsedMarkdownNode, 
    stack: List[ParsedMarkdownNode], 
    root_nodes: List[ParsedMarkdownNode]
):
    """
    Finds the correct parent for the new node based on heading level.
    Updates the stack and root_nodes list accordingly.
    """
    # Pop nodes from the stack until we find a parent with a strictly higher hierarchy (lower level number)
    while stack and stack[-1].level >= new_node.level:
        stack.pop()
        
    if stack:
        # The node at the top of the stack is the proper parent
        stack[-1].add_child(new_node)
    else:
        # If stack is empty, there is no parent; this is a top-level root node
        root_nodes.append(new_node)
        
    # Push the new node to the stack to become the potential parent for subsequent lines
    stack.append(new_node)


def should_ignore_line(line: str, is_active_node_present: bool) -> bool:
    """
    Determines whether a line should be completely ignored.
    We ignore empty lines before any heading, images, and tables.
    """
    if not line and not is_active_node_present:
        return True
    if is_image(line):
        return True
    if is_table_row(line):
        return True
    return False

# ---------------------------------------------------------
# Main Parsing Logic
# ---------------------------------------------------------

def parse_markdown_lines(lines: List[str]) -> List[ParsedMarkdownNode]:
    """
    Parses a list of markdown lines and builds a hierarchy of nodes.
    Uses single-responsibility helper functions for maintainability.
    """
    root_nodes: List[ParsedMarkdownNode] = []
    stack: List[ParsedMarkdownNode] = []
    current_node: Optional[ParsedMarkdownNode] = None
    
    for line in lines:
        stripped_line = line.strip()
        
        # 1. Check if the line should be skipped
        if should_ignore_line(stripped_line, current_node is not None):
            continue
            
        # 2. Check if the line is a heading
        heading_data = parse_heading(stripped_line)
        
        if heading_data:
            # 3. Create a new node for the heading
            level, text = heading_data
            new_node = ParsedMarkdownNode(heading=text, level=level)
            
            # 4. Attach it to the tree
            attach_node_to_hierarchy(new_node, stack, root_nodes)
            current_node = new_node
            
        else:
            # 5. Otherwise, append text to the current active node
            if current_node is not None:
                current_node.body_text += line
                
    return root_nodes


def parse_markdown_file(file_path: str) -> List[ParsedMarkdownNode]:
    """
    Reads a markdown file from the given path and triggers the parser.
    """
    logger.info(f"Starting to parse markdown file: {file_path}")
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    result = parse_markdown_lines(lines)
    logger.info(f"Successfully parsed {len(result)} root nodes from {file_path}")
    return result
