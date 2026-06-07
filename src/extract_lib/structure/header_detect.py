def detect_header_row(rows):
    if not rows:
        return None
    best_i = 0
    best_score = -1
    for i, row in enumerate(rows[:5]):
        text_cells = sum(1 for c in row if isinstance(c, str) and c.strip())
        numeric_cells = 0
        for c in row:
            s = str(c or "").strip().replace(",", "")
            if s and s.replace(".", "", 1).replace("-", "", 1).isdigit():
                numeric_cells += 1
        score = text_cells - numeric_cells
        if score > best_score:
            best_score = score
            best_i = i
    return best_i
