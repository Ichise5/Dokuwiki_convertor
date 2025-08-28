from odf.opendocument import load
from odf.text import P, H, List, ListItem
from odf.table import Table
from odf.draw import Frame
import zipfile
import os
from odt_dokuwiki_converter import (
    convert_odt_paragraph_to_dokuwiki,
    convert_odt_table_to_dokuwiki,
    convert_odt_list_item_to_dokuwiki,
    get_image_path_from_frame
)

def parse_odt_and_convert_to_dokuwiki(odt_file_path, image_output_folder="images"):
    dokuwiki_content = []
    doc = load(odt_file_path)
    extracted_image_names = []

    if not os.path.exists(image_output_folder):
        os.path.makedirs(image_output_folder)

    # Extract images first
    with zipfile.ZipFile(odt_file_path, 'r') as zf:
        for member in zf.namelist():
            if member.startswith('Pictures/') and not member.endswith('/'):
                filename = os.path.basename(member)
                output_path = os.path.join(image_output_folder, filename)
                with open(output_path, 'wb') as outfile:
                    outfile.write(zf.read(member))
                extracted_image_names.append(filename)

    for element in doc.body.childNodes:
        if isinstance(element, (P, H)):
            dokuwiki_content.extend(convert_odt_paragraph_to_dokuwiki(element))
        elif isinstance(element, Table):
            dokuwiki_content.extend(convert_odt_table_to_dokuwiki(element))
        elif isinstance(element, List):
            for item in element.getElementsByType(ListItem):
                dokuwiki_content.extend(convert_odt_list_item_to_dokuwiki(item))
        elif isinstance(element, Frame):
            image_filename = get_image_path_from_frame(element)
            if image_filename and image_filename in extracted_image_names:
                dokuwiki_content.append(f"{{{{{image_filename}|}}}}")

    return "\n".join(dokuwiki_content)
