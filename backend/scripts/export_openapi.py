import json
import sys
from pathlib import Path

# Add backend folder to Python path
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BACKEND_DIR))

from app.main import app

openapi_schema = app.openapi()

output_path = BACKEND_DIR / "openapi.json"

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(openapi_schema, f, indent=2)

print(f"openapi.json exported successfully at: {output_path}")