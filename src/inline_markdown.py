from textnode import TextNode, TextType
import re

def split_nodes_delimiter(nodes, delimiter, text_type):
    new_nodes = []
    for old_node in nodes:
        if old_node.text_type != TextType.TEXT: # enum to enum equivalence?
            new_nodes.append(old_node)
        else:
            parts = old_node.text.split(delimiter)
            if len(parts) % 2 == 0:
                raise Exception("invalid markdown syntax: unmatched delimiter")
            for i in range(len(parts)):
                part = parts[i]
                if i % 2 == 0 and part != "":
                    new_nodes.append(TextNode(part, TextType.TEXT))
                elif i % 2 == 1 and part != "":
                    new_nodes.append(TextNode(part, text_type))
    return new_nodes

def extract_markdown_images(text):
    pattern = r"!\[([^\[\]]*)\]\(([^\(\)]*)\)"
    matches = re.findall(pattern, text)
    return matches


def extract_markdown_links(text):
    pattern = r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)"
    matches = re.findall(pattern, text)
    return matches

def split_nodes_image(nodes):
    new_nodes = []
    for old_node in nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        
        text = old_node.text
        extracts = extract_markdown_images(text)
        
        if extracts == []:
            new_nodes.append(old_node)
        else:
            remaining = old_node.text
            
            for alt, url in extracts:
                full_markdown = f"![{alt}]({url})"
                pieces = remaining.split(full_markdown, 1)
                
                if len(pieces[0]) != 0:
                    new_nodes.append(TextNode(pieces[0], TextType.TEXT,))
                new_nodes.append(TextNode(alt, TextType.IMAGE, url))
                remaining = pieces[1]
            
            if len(remaining) != 0:
                new_nodes.append(TextNode(remaining, TextType.TEXT))
    
    return new_nodes
    
def split_nodes_link(nodes):
    new_nodes = []
    for old_node in nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue
        
        text = old_node.text
        extracts = extract_markdown_links(text)
        
        if extracts == []:
            new_nodes.append(old_node)
        else:
            remaining = old_node.text
            
            for anchor_text, url in extracts:
                full_markdown = f"[{anchor_text}]({url})"
                pieces = remaining.split(full_markdown, 1)
                
                if len(pieces[0]) != 0:
                    new_nodes.append(TextNode(pieces[0], TextType.TEXT,))
                new_nodes.append(TextNode(anchor_text, TextType.LINK, url))
                remaining = pieces[1]
            
            if len(remaining) != 0:
                new_nodes.append(TextNode(remaining, TextType.TEXT))
    
    return new_nodes



def text_to_textnodes(text):
    nodes = [TextNode(text, TextType.TEXT)]
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)
    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)
    return nodes