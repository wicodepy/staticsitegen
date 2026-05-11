from enum import Enum
from inline_markdown import text_to_textnodes
from htmlnode import ParentNode, LeafNode
from textnode import text_node_to_html_node, TextNode, TextType


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED = "unordered_list"
    ORDERED = "ordered_list"

def markdown_to_blocks(markdown):
    blocks = markdown.split("\n\n")
    filtered = [s.strip() for s in blocks if s.strip()]
    return filtered

def block_to_block_type(markdown):
    lines = markdown.split("\n")
    
    count = 0
    for ch in markdown:
        if ch == "#":
            count += 1
        else:
            break
    if 1 <= count <=6 and count < len(markdown) and markdown[count] == " ":
        return BlockType.HEADING
    
    if markdown.startswith("```\n") and markdown.endswith("```"):
        return BlockType.CODE
    
    is_quote = True
    for line in lines:
        if not line.startswith(">"):
            is_quote = False
            break
    if is_quote:
        return BlockType.QUOTE

    is_unordered = True
    for line in lines:
        if not line.startswith("- "):
            is_unordered = False
            break
    if is_unordered:
        return BlockType.UNORDERED
    
    
    for i, line in enumerate(lines, start = 1):
        expected_prefix = f"{i}. "
        if not line.startswith(expected_prefix):
            break
    else:
        return BlockType.ORDERED
    
    
    return BlockType.PARAGRAPH

def markdown_to_html_node(markdown):
    sections = markdown_to_blocks(markdown)   #Split the markdown into blocks
    nodes = []
    for section in sections:                    # Loop over each block
        section_type = block_to_block_type(section)         #Based on the type of block, create a new HTMLNode with the proper data
        
        if section_type == BlockType.PARAGRAPH:
            text = section.replace("\n", " ")
            children = text_to_children(text)
            block_HTML_node = ParentNode("p",children, props=None) 
            nodes.append(block_HTML_node)
        
        elif section_type == BlockType.HEADING:
            text = section
            count = 0
            while text.startswith("#"):
                text = text[1:]
                count += 1
            if count > 6:
                raise ValueError("Too many #'s")
            text = text.lstrip()
            children = text_to_children(text)
            block_HTML_node = ParentNode(f"h{count}",children, props=None) 
            nodes.append(block_HTML_node)
        
        elif section_type == BlockType.QUOTE:
            lines = section.split("\n")
            li_nodes = []
            for line in lines:
                if not line.startswith(">"):
                    raise ValueError("invalid quote block")
                cleaned = line[1:].strip()
                li_nodes.append(cleaned)
            text = " ".join(li_nodes) 
            children = text_to_children(text)  #helper function
            block_HTML_node = ParentNode("blockquote",children, props=None) 
            nodes.append(block_HTML_node)
        
        elif section_type == BlockType.CODE:
            lines = section.split("\n")
            inner = "\n".join(lines[1:-1])
            text = inner + "\n"
            text_node = TextNode(text, TextType.TEXT)
            leaf = text_node_to_html_node(text_node)
            code_node = ParentNode("code", [leaf])
            pre_node = ParentNode("pre", [code_node])
            nodes.append(pre_node)
        
        elif section_type == BlockType.UNORDERED:
            lines = section.split("\n")
            li_nodes = []
            for line in lines:
                if not line.startswith("- "):
                    raise ValueError("invalid unordered list block")
                text = line[2:]
                children = text_to_children(text)
                parent = ParentNode("li", children)     
                li_nodes.append(parent)
            ul_node = ParentNode("ul", li_nodes)
            nodes.append(ul_node)    
        
        elif section_type == BlockType.ORDERED:
            lines = section.split("\n")
            li_nodes = []
            for line in lines:
                _, _, text = line.partition(". ")
                children = text_to_children(text)
                parent = ParentNode("li", children)     
                li_nodes.append(parent)
            ol_node = ParentNode("ol", li_nodes)
            nodes.append(ol_node)      

    return ParentNode("div", nodes)


def text_to_children(text):
    text_nodes = text_to_textnodes(text)
    children = []
    for text_node in text_nodes:
        leaf = text_node_to_html_node(text_node)
        children.append(leaf)
    return children
        
       






