from pathlib import Path
from core import load_assets, build_database

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    assets = load_assets(root / "assets")
    build_database(assets, root / "build" / "assets.sqlite")
    print(f"Built {len(assets)} assets")
