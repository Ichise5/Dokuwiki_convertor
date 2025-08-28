import docx

def convert_paragraph_to_dokuwiki(paragraph):
    dokuwiki_paragraph = []
    style_name = getattr(paragraph.style, 'name', '')

    if style_name == 'Heading 1':
        dokuwiki_paragraph.append(f"====== {paragraph.text.strip()} ======")
    elif style_name == 'Heading 2':
        dokuwiki_paragraph.append(f"===== {paragraph.text.strip()} =====")
    elif style_name == 'Heading 3':
        dokuwiki_paragraph.append(f"==== {paragraph.text.strip()} ====")
    elif style_name == 'Heading 4':
        dokuwiki_paragraph.append(f"=== {paragraph.text.strip()} ===")
    elif style_name == 'Heading 5':
        dokuwiki_paragraph.append(f"== {paragraph.text.strip()} ==")
    elif style_name == 'Strong': # For ODT bold heuristic
        dokuwiki_paragraph.append(f"**{paragraph.text.strip()}**")
    elif style_name == 'Emphasis': # For ODT italic heuristic
        dokuwiki_paragraph.append(f"//{paragraph.text.strip()}//")
    else:
        current_paragraph_text = []
        if hasattr(paragraph, 'runs'):
            for run in paragraph.runs:
                run_text = run.text
                if hasattr(run, 'bold') and run.bold:
                    run_text = f"**{run_text}**"
                if hasattr(run, 'italic') and run.italic:
                    run_text = f"//{run_text}//"
                current_paragraph_text.append(run_text)
        else:
            current_paragraph_text.append(paragraph.text)

        if current_paragraph_text:
            dokuwiki_paragraph.append("".join(current_paragraph_text))

    return dokuwiki_paragraph

def convert_table_to_dokuwiki(table):
    dokuwiki_table = []
    for i, row in enumerate(table.rows):
        row_cells = []
        for cell in row.cells:
            cell_text = cell.text.strip()
            row_cells.append(cell_text.replace('|', '\|'))  # Escape pipes within cell text
        
        if i == 0:  # Header row
            dokuwiki_table.append(f"^ {' ^ '.join(row_cells)} ^")
        else:
            dokuwiki_table.append(f"| {' | '.join(row_cells)} |")
    return dokuwiki_table

def convert_list_item_to_dokuwiki(paragraph, level=0, is_ordered=False):
    prefix = '  ' * level
    marker = '-' if not is_ordered else '-'
    return f"{prefix}{marker} {paragraph.text.strip()}"
