from textnode import TextNode, TextType
import os, shutil
from block_markdown import markdown_to_html_node
from htmlnode import ParentNode, LeafNode

basepath = sys.argv

def copy_src_to_dest(source, destination):
    #It should first delete all the contents of the destination path (public) to ensure that the copy is clean.
    if os.path.exists(destination):
        shutil.rmtree(destination)
    os.mkdir(destination)
    
    #It should copy all files and subdirectories, nested files, etc.
    path_list = os.listdir(source)
    for item in path_list:
        abs_src_path = os.path.join(source, item)
        abs_dest_path = os.path.join(destination, item)
        if os.path.isfile(abs_src_path):
            shutil.copy(abs_src_path, abs_dest_path)
        else:
            copy_src_to_dest(abs_src_path, abs_dest_path)  # RECURSION

def extract_title(markdown):
    for line in markdown.split("\n"):
        # if this line is an h1 markdown heading:
        if line.startswith("# "):
            # remove the leading # and whitespace
            line = line[1:].strip()
            # return the line
            return line
    raise Exception("no h1 header")

def generate_page(from_path, template_path, dest_path):
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    with open(from_path) as f:
        markdown_contents =  f.read()
    with open(template_path) as t:
        template_contents = t.read()
    #5.4 Use your markdown_to_html_node function and .to_html() method to convert the markdown file to an HTML string.
    html_node = markdown_to_html_node(markdown_contents)
    html_string = html_node.to_html()
    #5.5 Use the extract_title function to grab the title of the page.
    page_title = extract_title(markdown_contents)
    #5.6 Replace the {{ Title }} and {{ Content }} placeholders in the template with the HTML and title you generated.
    new_template = template_contents.replace("{{ Title }}", page_title)
    new_template = new_template.replace("{{ Content }}", html_string)
    #5.7 Write the new full HTML page to a file at dest_path. Be sure to create any necessary directories if they don't exist.
    dest_dir = os.path.dirname(dest_path)
    if dest_dir:
        os.makedirs(dest_dir, exist_ok=True)
    with open(dest_path, "w") as full:
        full.write(new_template)
    
def generate_pages_recursive(content_dir, template_path, public_dir):
    # look at everything inside dir_path_content
    # for each item:
    for item in os.listdir(content_dir):
        source_path = os.path.join(content_dir, item)
        dest_path = os.path.join(public_dir, item)
        # if it's a directory:
        if os.path.isdir(source_path):
            # recurse into it
            generate_pages_recursive(source_path, template_path, dest_path)
        # if it's a markdown file:
        elif source_path.endswith(".md"):
            # build the matching destination html path
            html_dest_path = dest_path.replace(".md", ".html")
            # call generate_page(...)
            generate_page(source_path, template_path, html_dest_path)

def generate_pages_recursive(dir_path_content, template_path, dest_dir_path):

def main():
    copy_src_to_dest("static", "public")
    generate_pages_recursive("content", "template.html", "public")
main()
