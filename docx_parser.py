import os
import docx
from dokuwiki_converter import (
    convert_paragraph_to_dokuwiki,
    convert_table_to_dokuwiki,
    convert_list_item_to_dokuwiki,
)
from image_chart_extractor import (
    extract_images_and_charts,
    extract_excel_object,
)


def convert_docx_to_dokuwiki(docx_path, output_dir=".", image_dir="images"):
    """
    Converts a Word document to DokuWiki format, extracting images and charts.

    Args:
        docx_path (str): Path to the input .docx file.
        output_dir (str): Directory where the .wiki file and image folder
                          will be saved.
        image_dir (str): Subdirectory within output_dir to save extracted
                         images.
    """
    if not os.path.exists(docx_path):
        print(f"Error: Word document not found at {docx_path}")
        return

    document = docx.Document(docx_path)
    dokuwiki_content = []

    base_name = os.path.splitext(os.path.basename(docx_path))[0]
    output_image_path = os.path.join(output_dir, image_dir)
    os.makedirs(output_image_path, exist_ok=True)

    extracted_image_rIds = set()
    image_counter = 0

    list_level = 0
    is_in_list = False
    for element in document.element.body:
        if element.tag.endswith("p"):  # Paragraph
            paragraph = docx.text.paragraph.Paragraph(element, document)

            # Check for lists
            if paragraph.style.name.startswith("List Paragraph"):
                if not is_in_list:
                    is_in_list = True
                    list_level = (
                        len(paragraph.text) - len(paragraph.text.lstrip())
                    ) // 4  # Estimate level
                dokuwiki_content.append(
                    convert_list_item_to_dokuwiki(paragraph, list_level)
                )
            else:
                if is_in_list:
                    is_in_list = False
                    list_level = 0

                # Handle images and charts within paragraphs
                paragraph_dokuwiki = []
                for run in paragraph.runs:
                    run_dokuwiki, image_counter = extract_images_and_charts(
                        document,
                        run._element,
                        output_image_path,
                        image_dir,
                        extracted_image_rIds,
                        image_counter,
                    )
                    if run_dokuwiki:
                        paragraph_dokuwiki.extend(run_dokuwiki)

                # Add the paragraph content itself
                paragraph_dokuwiki.extend(convert_paragraph_to_dokuwiki(paragraph))
                dokuwiki_content.extend(paragraph_dokuwiki)

            # Attempt to extract OLE objects (Excel charts, etc.)
            ole_objects_dokuwiki = extract_excel_object(
                document, element, output_dir, image_dir, image_counter
            )
            if ole_objects_dokuwiki:
                dokuwiki_content.extend(ole_objects_dokuwiki)

        elif element.tag.endswith("tbl"):  # Table
            table = docx.table.Table(element, document)
            dokuwiki_content.extend(convert_table_to_dokuwiki(table))

    output_wiki_file = os.path.join(output_dir, f"{base_name}.wiki")
    with open(output_wiki_file, "w", encoding="utf-8") as f:
        for item in dokuwiki_content:
            f.write(f"{item}\n")

    print("Conversion complete. " f"DokuWiki content saved to {output_wiki_file}")
