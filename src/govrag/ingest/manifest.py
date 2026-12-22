"""Load the document manifest that gives each source file its id, version, status and source."""

import json
from dataclasses import dataclass
from pathlib import Path

VALID_STATUSES = ("current", "superseded")
REQUIRED_FIELDS = ("doc_id", "file", "version", "status", "source")
VALID_STRUCTURES = (None, "eu-regulation")


@dataclass(frozen=True)
class DocumentMeta:
    doc_id: str
    file: str  # path relative to the raw data folder
    version: str
    status: str  # "current" or "superseded"
    source: str
    structure: str | None = None  # "eu-regulation" splits by recital and article


def load_manifest(path: Path) -> dict[str, DocumentMeta]:
    """Read the JSON manifest and return metadata keyed by doc_id.

    Raises ValueError with a message that names the entry when a field is
    missing, a status is not valid, or a doc_id is repeated.
    """
    entries = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(entries, list):
        raise TypeError(f"{path} must contain a JSON list of documents.")

    manifest: dict[str, DocumentMeta] = {}
    for index, entry in enumerate(entries):
        missing = [field for field in REQUIRED_FIELDS if field not in entry]
        if missing:
            raise ValueError(
                f"Manifest entry #{index} in {path} is missing fields: {', '.join(missing)}."
            )
        if entry["status"] not in VALID_STATUSES:
            raise ValueError(
                f"Manifest entry '{entry['doc_id']}' has status '{entry['status']}'. "
                f"Valid statuses: {', '.join(VALID_STATUSES)}."
            )
        if entry.get("structure") not in VALID_STRUCTURES:
            raise ValueError(
                f"Manifest entry '{entry['doc_id']}' has an unknown structure "
                f"'{entry['structure']}'."
            )
        if entry["doc_id"] in manifest:
            raise ValueError(f"Duplicate doc_id '{entry['doc_id']}' in {path}.")

        manifest[entry["doc_id"]] = DocumentMeta(
            doc_id=entry["doc_id"],
            file=entry["file"],
            version=entry["version"],
            status=entry["status"],
            source=entry["source"],
            structure=entry.get("structure"),
        )
    return manifest
