def cluster_cells(words):
    if not words:
        return []
    # Stable deterministic grouping by rounded bbox buckets when available.
    grouped = {}
    for w in words:
        if not isinstance(w, dict):
            continue
        key = (
            int(float(w.get("top", 0)) // 8),
            int(float(w.get("x0", 0)) // 30),
        )
        grouped.setdefault(key, []).append(str(w.get("text", "")).strip())
    out = []
    for (r, c), tokens in sorted(grouped.items()):
        out.append({"row_bucket": r, "col_bucket": c, "text": " ".join(t for t in tokens if t)})
    return out
