from odf.text import P, H, List, ListItem
from odf.table import Table, TableRow, TableCell
from odf.draw import Frame, Image
from odf.namespaces import OFFICENS, DRAWNS

def convert_odt_paragraph_to_dokuwiki(element):
    dokuwiki_paragraph = []
    if isinstance(element, H):
        level = int(element.attributes[(OFFICENS, 'outlinelevel')])
        dokuwiki_paragraph.append(f"{'=' * (7 - level)} {element.text.strip()} {'=' * (7 - level)}")
    elif isinstance(element, P):
        text = element.text.strip()
        if not text:
            return []
        
        # Basic bold/italic heuristic (can be improved with deeper style analysis)
        if 'strong' in element.attributes.get((OFFICENS, 'stylename'), '').lower():
            text = f"**{text}**"
        if 'emphasis' in element.attributes.get((OFFICENS, 'stylename'), '').lower():
            text = f"//{text}//"
        
        dokuwiki_paragraph.append(text)
    return dokuwiki_paragraph

def convert_odt_table_to_dokuwiki(table):
    dokuwiki_table = []
    for i, row in enumerate(table.getElementsByType(TableRow)):
        row_cells = []
        for cell in row.getElementsByType(TableCell):
            cell_text = ""
            for p in cell.getElementsByType(P):
                cell_text += p.text.strip() + " "
            row_cells.append(cell_text.strip().replace('|', '\|'))
        
        if i == 0:  # Header row
            dokuwiki_table.append(f"^ {' ^ '.join(row_cells)} ^")
        else:
            dokuwiki_table.append(f"| {' | '.join(row_cells)} |")
    return dokuwiki_table

def convert_odt_list_item_to_dokuwiki(item, level=0, is_ordered=False):
    prefix = '  ' * level
    marker = '-' if not is_ordered else '-' # ODT doesn't directly distinguish ordered/unordered in a simple way here, needs deeper parsing
    list_content = []
    for p in item.getElementsByType(P):
        list_content.append(f"{prefix}{marker} {p.text.strip()}")
    return list_content

def get_image_path_from_frame(frame):
    for elm in frame.childNodes:
        if isinstance(elm, Image):
            xlink_href = elm.attributes.get(('http://www.w3.org/1999/xlink', 'href'))
            if xlink_href and not xlink_href.startswith('#'):
                return xlink_href.split('/')[-1]  # Return just the filename
    return None
