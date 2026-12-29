"""ML code search: TF-IDF over overlapping code chunks, ranked by cosine similarity."""
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

SKIP = {".git", ".env", ".venv", "node_modules", "__pycache__"}
EXTS = {".py", ".ts", ".js", ".md", ".java", ".cpp", ".json", ".toml", ".yaml"}


def chunks(root: Path, size=40, step=30):
    for f in root.rglob("*"):
        if not f.is_file() or f.suffix not in EXTS or SKIP & set(f.relative_to(root).parts):
            continue
        if f.is_symlink() or f.stat().st_size > 200_000:
            continue
        lines = f.read_text(errors="ignore").splitlines()
        for i in range(0, len(lines), step):
            yield f"{f.relative_to(root)}:{i + 1}", "\n".join(lines[i:i + size])


def search(root: Path, query: str, k=4) -> str:
    data = list(chunks(Path(root)))
    if not data:
        return "No files to search."
    vec = TfidfVectorizer(token_pattern=r"[A-Za-z][a-z0-9]+|[A-Z]+")
    try:
        matrix = vec.fit_transform(f"{name} {text}" for name, text in data)
    except ValueError:
        return "No searchable text."
    scores = linear_kernel(vec.transform([query]), matrix)[0]
    top = scores.argsort()[::-1][:k]
    return "\n\n".join(f"## {data[i][0]} (score {scores[i]:.2f})\n{data[i][1]}"
                       for i in top if scores[i] > 0) or "No matches."
