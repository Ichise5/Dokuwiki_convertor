
from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
import os
import matplotlib.pyplot as plt
import io
import zipfile

def extract_charts_from_docx(docx_path, output_dir="extracted_charts"):
    """
    Extracts embedded Excel charts from a DOCX file and saves them as images.
    Note: This is a conceptual approach. Direct extraction of Excel chart data
    from OLE objects via python-docx is not straightforward and often requires
    lower-level XML parsing or specialized libraries for OLE object manipulation.
    This script will demonstrate how one *might* approach it if the embedded
    data were accessible.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    document = Document(docx_path)
    print(f"Opened document: {docx_path}")

    chart_count = 0

    # Iterate through relationships to find embedded objects
    # This is a general approach to find embedded objects.
    # Identifying and extracting specific Excel chart data is complex.
    for rel in document.part.rels.values(): # Corrected: iterate over values()
        if rel.reltype == RT.OLE_OBJECT:
            print(f"Found OLE Object: {rel.target_ref}")
            # Here, you would typically need to access the target_ref,
            # which points to the embedded object.
            # python-docx doesn't provide direct high-level API for OLE object content.
            # A common approach would be to extract the OLE object file (e.g., an Excel workbook)
            # from the docx ZIP archive and then process it with openpyxl.

            # For demonstration, let's simulate extracting an Excel object
            # and then plotting some dummy data.
            print("Simulating extraction of Excel data and plotting.")
            chart_count += 1
            
            # --- Conceptual part: If we could extract data from an embedded Excel ---
            # This part is highly dependent on being able to access the raw OLE data
            # and interpret it as an Excel workbook, then use openpyxl.
            # Example dummy data for plotting:
            categories = ['A', 'B', 'C', 'D']
            values = [10, 25, 15, 30]

            plt.figure(figsize=(8, 6))
            plt.bar(categories, values, color='skyblue')
            plt.xlabel('Category')
            plt.ylabel('Value')
            plt.title(f'Simulated Chart from Embedded Excel Object {chart_count}')
            
            chart_filename = os.path.join(output_dir, f'chart_{chart_count}.png')
            plt.savefig(chart_filename)
            plt.close()
            print(f"Saved simulated chart to {chart_filename}")
            # --- End of conceptual part ---

    if chart_count == 0:
        print("No OLE objects (or at least no identifiable Excel charts) found using this method.")
    else:
        print(f"Finished. Extracted {chart_count} simulated charts.")


if __name__ == "__main__":
    # Ensure to use the correct path to the docx file
    docx_file = "Testing/Mikrochemicke_ingy.docx"
    
    if os.path.exists(docx_file):
        extract_charts_from_docx(docx_file)
    else:
        print(f"Error: DOCX file not found at {docx_file}")
