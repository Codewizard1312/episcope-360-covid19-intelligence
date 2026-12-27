"""Package EpiScope_360_FINAL.twb + 7 Hyper extracts into portable EpiScope_360_FINAL.twbx."""
from __future__ import annotations
import hashlib, json, zipfile
from pathlib import Path
import lxml.etree as ET

TWB_IN = Path("tableau/EpiScope_360_FINAL.twb")
TWBX_OUT = Path("tableau/EpiScope_360_FINAL.twbx")

def package_twbx() -> dict:
    tree = ET.parse(str(TWB_IN))
    root = tree.getroot()
    hyper_files = []
    for hc in root.findall(".//named-connection/connection[@class='hyper']"):
        rel = hc.get("dbname", "")
        src = (TWB_IN.parent / rel).resolve()
        if not src.exists():
            raise FileNotFoundError(f"Missing Hyper referenced by TWB: {src}")
        arc_path = f"Data/{src.name}"
        hc.set("dbname", arc_path)
        if (src, arc_path) not in hyper_files:
            hyper_files.append((src, arc_path))

    twb_bytes = ET.tostring(root, xml_declaration=True, encoding="utf-8", pretty_print=False)
    TWBX_OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(TWBX_OUT, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.writestr(TWB_IN.name, twb_bytes)
        for src, arc in hyper_files:
            zf.write(src, arcname=arc)

    sha = hashlib.sha256(TWBX_OUT.read_bytes()).hexdigest().upper()
    info = {
        "twbx_path": str(TWBX_OUT),
        "size_bytes": TWBX_OUT.stat().st_size,
        "sha256": sha,
        "packaged_hyper_count": len(hyper_files),
        "entries": [TWB_IN.name] + [arc for _, arc in hyper_files],
    }
    Path("automation/twbx_manifest.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print(f"Packaged {TWBX_OUT} ({info['size_bytes']:,} bytes) | SHA-256: {sha[:16]}... | {len(hyper_files)} Hyper extracts")
    return info

if __name__ == "__main__":
    package_twbx()
