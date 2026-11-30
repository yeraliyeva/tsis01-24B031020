"""Render docs/diagrams/*.puml to PNG through the public PlantUML server (HTTPS).

No Java is needed locally. The diagrams contain no personal data, so sending them
to plantuml.com is acceptable. Usage: python3 tools/render_diagrams.py
"""
import pathlib
import urllib.request
import zlib

ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"


def encode(text):
    data = zlib.compress(text.encode("utf-8"), 9)[2:-4]  # raw deflate, as PlantUML expects
    out, bits, nbits = [], 0, 0
    for byte in data:
        bits, nbits = (bits << 8) | byte, nbits + 8
        while nbits >= 6:
            nbits -= 6
            out.append(ALPHABET[(bits >> nbits) & 0x3F])
    if nbits:
        out.append(ALPHABET[(bits << (6 - nbits)) & 0x3F])
    return "".join(out)


def main():
    folder = pathlib.Path(__file__).resolve().parent.parent / "docs" / "diagrams"
    for src in sorted(folder.glob("*.puml")):
        url = "https://www.plantuml.com/plantuml/png/" + encode(src.read_text("utf-8"))
        req = urllib.request.Request(url, headers={"User-Agent": "tsis01-diagrams"})
        png = urllib.request.urlopen(req, timeout=60).read()
        src.with_suffix(".png").write_bytes(png)
        print("rendered", src.name, len(png), "bytes")


if __name__ == "__main__":
    main()
