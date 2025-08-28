import os
from utils import sanitize_filename

# Define namespaces for lxml lookups
namespaces = {
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
    "cx": "http://schemas.microsoft.com/office/drawing/2014/chartex",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
}


def extract_images_and_charts(
    document, element, output_image_path, image_dir, extracted_image_rIds, image_counter
):
    dokuwiki_content = []
    for drawing in element.findall(".//wp:drawing", namespaces=namespaces):
        inline_or_anchor = drawing.find(
            ".//wp:inline", namespaces=namespaces
        ) or drawing.find(".//wp:anchor", namespaces=namespaces)

        if inline_or_anchor is not None:
            # --- Chart Handling ---
            graphic_data = inline_or_anchor.find(
                ".//a:graphic/a:graphicData", namespaces=namespaces
            )
            if graphic_data is not None:
                chart_element = graphic_data.find(
                    ".//c:chart", namespaces=namespaces
                ) or graphic_data.find(".//cx:chart", namespaces=namespaces)
                if chart_element is not None:
                    chart_title_element = chart_element.find(
                        ".//c:title/c:tx/c:v", namespaces=namespaces
                    ) or chart_element.find(
                        ".//cx:title/cx:tx/cx:v", namespaces=namespaces
                    )
                    chart_title = (
                        chart_title_element.text
                        if chart_title_element is not None
                        else "Untitled Chart"
                    )

                    # Check for direct image embedding of chart
                    blip = graphic_data.find(".//a:blip", namespaces=namespaces)

                    if blip is not None:
                        rId = blip.get(f'{{{namespaces["r"]}}}embed')
                        if rId and rId not in extracted_image_rIds:
                            extracted_image_rIds.add(rId)
                            try:
                                image_part = document.part.related_parts[rId]
                                image_counter += 1
                                image_ext = image_part.content_type.split("/")[-1]

                                alt_text = f"Chart: {chart_title}"
                                doc_pr_element = inline_or_anchor.find(
                                    ".//wp:docPr", namespaces=namespaces
                                )
                                if doc_pr_element is not None:
                                    alt_text = doc_pr_element.get(
                                        "descr",
                                        doc_pr_element.get("name", alt_text),
                                    )

                                image_filename = (
                                    f"{sanitize_filename(alt_text)}_{image_counter}."
                                    f"{image_ext}"
                                )
                                image_save_path = os.path.join(
                                    output_image_path, image_filename
                                )

                                print(
                                    f"DEBUG: Writing chart image to {image_save_path}"
                                )
                                with open(image_save_path, "wb") as img_file:
                                    img_file.write(image_part.blob)

                                dokuwiki_content.append(
                                    f"{{:{image_dir}:{image_filename}|{alt_text}}}"
                                )
                            except KeyError:
                                print(
                                    f"Warning: Could not find chart image part for "
                                    f"embed ID {rId}"
                                )
                            except Exception as e:
                                print(f"Error processing chart image {rId}: {e}")
                    else:
                        # Placeholder for charts not embedded as simple images
                        # (e.g., Excel objects). Attempt to extract chart XML for
                        # more advanced parsing later.
                        chart_rel_id = chart_element.get(f'{{{namespaces["r"]}}}id')
                        if chart_rel_id:
                            try:
                                chart_part = document.part.related_parts[chart_rel_id]
                                if (
                                    chart_part.content_type
                                    == "application/vnd.openxmlformats-officedocument.drawingml.chart+xml"
                                ):
                                    chart_name = f"chart_{image_counter}.xml"
                                    chart_save_path = os.path.join(
                                        output_image_path, chart_name
                                    )
                                    with open(chart_save_path, "wb") as chart_file:
                                        chart_file.write(chart_part.blob)
                                    print(
                                        f"DEBUG: Extracted chart XML to "
                                        f"{chart_save_path}"
                                    )
                                    dokuwiki_content.append(
                                        f"{{:chart_placeholder.png|Chart: "
                                        f"{chart_title} (Data extracted to "
                                        f"{chart_name})}}"
                                    )
                                else:
                                    dokuwiki_content.append(
                                        f"{{:chart_placeholder.png|Chart: "
                                        f"{chart_title} (Rendering not supported)}}"
                                    )
                            except KeyError:
                                print(
                                    f"Warning: Could not find chart part for "
                                    f"relationship ID {chart_rel_id}"
                                )
                            except Exception as e:
                                print(
                                    f"Error extracting chart XML "
                                    f"{chart_rel_id}: {e}"
                                )
                        else:
                            dokuwiki_content.append(
                                f"{{:chart_placeholder.png|Chart: "
                                f"{chart_title} (Rendering not supported)}}"
                            )
                    continue  # Move to the next drawing element after handling a chart

            # --- Image Handling (non-chart) ---
            blip = inline_or_anchor.find(".//a:blip", namespaces=namespaces)

            if blip is not None:
                rId = blip.get(f'{{{namespaces["r"]}}}embed')
                if rId and rId not in extracted_image_rIds:
                    extracted_image_rIds.add(rId)
                    try:
                        image_part = document.part.related_parts[rId]
                        image_counter += 1
                        image_ext = image_part.content_type.split("/")[-1]

                        alt_text = f"image_{image_counter}"
                        doc_pr_element = inline_or_anchor.find(
                            ".//wp:docPr", namespaces=namespaces
                        )
                        if doc_pr_element is not None:
                            alt_text = doc_pr_element.get(
                                "descr",
                                doc_pr_element.get("name", alt_text),
                            )

                        image_filename = (
                            f"{sanitize_filename(alt_text)}_{image_counter}."
                            f"{image_ext}"
                        )
                        image_save_path = os.path.join(
                            output_image_path, image_filename
                        )

                        print(f"DEBUG: Writing image to {image_save_path}")
                        with open(image_save_path, "wb") as img_file:
                            img_file.write(image_part.blob)

                        dokuwiki_content.append(
                            f"{{:{image_dir}:{image_filename}|{alt_text}}}"
                        )
                    except KeyError:
                        print(f"Warning: Could not find image part for embed ID {rId}")
                    except Exception as e:
                        print(f"Error processing image {rId}: {e}")

    return dokuwiki_content, image_counter


def extract_excel_object(document, element, output_dir, image_dir, image_counter_start):
    dokuwiki_content = []
    current_image_counter = image_counter_start

    # Find all w:object elements, which can contain OLE objects
    for ole_object_element in element.findall(".//w:object", namespaces=namespaces):
        shape_id = ole_object_element.get(f'{{{namespaces["r"]}}}id')
        if shape_id:
            try:
                ole_part = document.part.related_parts[shape_id]
                # Check for common Excel content types
                if ole_part.content_type in [
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    "application/vnd.ms-excel",
                    "application/vnd.ms-office.chart",
                    "application/vnd.ms-excel.chart",
                ]:
                    current_image_counter += 1
                    # Determine a suitable file extension
                    if "spreadsheetml.sheet" in ole_part.content_type:
                        ext = "xlsx"
                    elif (
                        "ms-excel" in ole_part.content_type
                        or "ms-office.chart" in ole_part.content_type
                    ):
                        ext = "xls"
                    else:
                        ext = "bin"  # Fallback for unknown Excel-related types

                    # Generate a filename
                    excel_filename = (
                        f"embedded_excel_chart_{current_image_counter}.{ext}"
                    )
                    excel_save_path = os.path.join(
                        output_dir, image_dir, excel_filename
                    )

                    # Ensure the output directory for images exists
                    # (it should be created by convert_docx_to_dokuwiki)
                    os.makedirs(os.path.join(output_dir, image_dir), exist_ok=True)

                    print(
                        f"DEBUG: Extracting embedded Excel object to {excel_save_path}"
                    )
                    with open(excel_save_path, "wb") as f:
                        f.write(ole_part.blob)

                    # Create a DokuWiki link to the extracted Excel file
                    dokuwiki_content.append(
                        f"{{:{image_dir}:{excel_filename}|View Embedded Excel "
                        f"Chart (opens {ext.upper()} file)}}"
                    )
                else:
                    print(
                        f"DEBUG: Found OLE object with rId: {shape_id}, "
                        f"but not recognized as Excel. Content Type: "
                        f"{ole_part.content_type}"
                    )
            except KeyError:
                print(f"Warning: Could not find OLE object part for rId " f"{shape_id}")
            except Exception as e:
                print(f"Error processing OLE object {shape_id}: {e}")
    return dokuwiki_content
