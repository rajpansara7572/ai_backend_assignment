from app.services.markdown_parser import parse_markdown_lines

def test_parse_markdown_headings():
    """Unit test to verify headings are parsed into a hierarchy correctly."""
    lines = [
        "# Main Title\n",
        "Some introductory body text.\n",
        "## Subtitle\n",
        "More details.\n"
    ]
    nodes = parse_markdown_lines(lines)
    
    assert len(nodes) == 1
    root = nodes[0]
    assert root.heading == "Main Title"
    assert root.level == 1
    assert "Some introductory body text." in root.body_text
    
    assert len(root.children) == 1
    child = root.children[0]
    assert child.heading == "Subtitle"
    assert child.level == 2
    assert "More details." in child.body_text

def test_ignore_images_and_tables():
    """Unit test to verify images and tables are properly ignored."""
    lines = [
        "# Document\n",
        "![alt text](https://example.com/img.png)\n",
        "| Header 1 | Header 2 |\n",
        "|---|---|\n",
        "| Data 1 | Data 2 |\n",
        "Valid body text.\n"
    ]
    nodes = parse_markdown_lines(lines)
    
    assert len(nodes) == 1
    root = nodes[0]
    assert "Valid body text." in root.body_text
    assert "![alt text]" not in root.body_text
    assert "| Header 1" not in root.body_text
