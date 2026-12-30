"""Synthetic, dependency-free project for cloud build verification."""
def summarize(values):
    values = list(values)
    if not values:
        raise ValueError("empty input")
    return {"count": len(values), "sum": sum(values), "mean": sum(values) / len(values)}
