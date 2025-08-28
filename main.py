import os
from docx_parser import convert_docx_to_dokuwiki
from odt_parser import parse_odt_and_convert_to_dokuwiki


def main():
    input_folder = "Testing"
    output_folder = "output"
    images_folder = os.path.join(output_folder, "images")

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    if not os.path.exists(images_folder):
        os.makedirs(images_folder)

    for filename in os.listdir(input_folder):
        file_path = os.path.join(input_folder, filename)
        if filename.endswith(".docx"):
            print(f"Processing DOCX: {filename}")
            convert_docx_to_dokuwiki(file_path, output_folder, images_folder)
            print(f"Converted DOCX to Dokuwiki: {os.path.join(output_folder, os.path.splitext(filename)[0] + '.wiki')}")

        # elif filename.endswith(".odt"):
        #     print(f"Processing ODT: {filename}")
        #     dokuwiki_content = parse_odt_and_convert_to_dokuwiki(file_path, images_folder)
        #     output_filename = os.path.splitext(filename)[0] + ".wiki"
        #     output_file_path = os.path.join(output_folder, output_filename)
        #     with open(output_file_path, "w", encoding="utf-8") as f:
        #         f.write(dokuwiki_content)
        #     print(f"Converted ODT to Dokuwiki: {output_file_path}")

if __name__ == "__main__":
    main()
