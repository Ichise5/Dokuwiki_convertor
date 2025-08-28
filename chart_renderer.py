
import xml.etree.ElementTree as ET
import matplotlib.pyplot as plt
import os

def render_chart_from_xml(xml_file_path, output_image_path):
    try:
        tree = ET.parse(xml_file_path)
        root = tree.getroot()

        # Define namespaces for easier parsing
        namespaces = {
            'c': 'http://schemas.openxmlformats.org/drawingml/2006/chart',
            'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
            'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
        }

        # --- Extract Chart Title ---
        chart_title = "Untitled Chart"
        title_element = root.find('.//c:title/c:tx/c:v', namespaces=namespaces)
        if title_element is not None:
            chart_title = title_element.text

        # --- Basic Chart Type Detection (Bar, Line, Pie) and Data Extraction ---
        # This is a highly simplified approach and will need significant expansion
        # to handle the full complexity of DrawingML charts.

        chart_data = {} # To store extracted series data

        # Look for common chart types and their data
        # Bar Chart
        bar_chart = root.find('.//c:barChart', namespaces=namespaces)
        if bar_chart is not None:
            chart_type = "bar"
            for ser in bar_chart.findall('.//c:ser', namespaces=namespaces):
                series_name_element = ser.find('.//c:tx/c:v', namespaces=namespaces)
                series_name = series_name_element.text if series_name_element is not None else "Series"

                cat_data = [cat.text for cat in ser.findall('.//c:cat/c:strLit/c:pt/c:v', namespaces=namespaces)]
                val_data = [float(val.text) for val in ser.findall('.//c:val/c:numLit/c:pt/c:v', namespaces=namespaces)]
                chart_data[series_name] = {'categories': cat_data, 'values': val_data}
            
            # Render Bar Chart
            plt.figure(figsize=(10, 6))
            for series_name, data in chart_data.items():
                plt.bar(data['categories'], data['values'], label=series_name)
            plt.title(chart_title)
            plt.xlabel("Category")
            plt.ylabel("Value")
            plt.legend()
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            plt.savefig(output_image_path)
            plt.close()
            print(f"Rendered bar chart to {output_image_path}")
            return

        # Line Chart (similar logic, expand as needed)
        line_chart = root.find('.//c:lineChart', namespaces=namespaces)
        if line_chart is not None:
            chart_type = "line"
            for ser in line_chart.findall('.//c:ser', namespaces=namespaces):
                series_name_element = ser.find('.//c:tx/c:v', namespaces=namespaces)
                series_name = series_name_element.text if series_name_element is not None else "Series"

                cat_data = [cat.text for cat in ser.findall('.//c:cat/c:strLit/c:pt/c:v', namespaces=namespaces)]
                val_data = [float(val.text) for val in ser.findall('.//c:val/c:numLit/c:pt/c:v', namespaces=namespaces)]
                chart_data[series_name] = {'categories': cat_data, 'values': val_data}
            
            # Render Line Chart
            plt.figure(figsize=(10, 6))
            for series_name, data in chart_data.items():
                plt.plot(data['categories'], data['values'], marker='o', label=series_name)
            plt.title(chart_title)
            plt.xlabel("Category")
            plt.ylabel("Value")
            plt.legend()
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            plt.savefig(output_image_path)
            plt.close()
            print(f"Rendered line chart to {output_image_path}")
            return


        # If no known chart type is found or successfully rendered
        print(f"Warning: Could not render chart from {xml_file_path}. Chart type not supported or data not found.")

    except ET.ParseError as e:
        print(f"Error parsing XML file {xml_file_path}: {e}")
    except FileNotFoundError:
        print(f"Error: XML file not found at {xml_file_path}")
    except Exception as e:
        print(f"An unexpected error occurred while rendering chart {xml_file_path}: {e}")

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 3:
        print("Usage: python chart_renderer.py <input_xml_file> <output_image_file>")
        sys.exit(1)

    input_xml = sys.argv[1]
    output_image = sys.argv[2]

    # Ensure the output directory exists
    output_dir = os.path.dirname(output_image)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)

    render_chart_from_xml(input_xml, output_image)
