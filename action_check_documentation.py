"""Validate source hashes, the print register, the books and their local links."""
import base64
from collections import Counter
import json
import re
from urllib.parse import unquote
import fitz
import yaml
from holder_catalogue import ROOT,records,viewer_url
from working_printed_pieces import digest


def check_prints(folder):
    index=yaml.safe_load((folder/"plates.yaml").read_bytes())
    counts=Counter()
    for file,validation in zip(index["files"],index["slice_validation"],strict=True):
        assert file["file"]==validation["file"]
        assert digest(folder/file["file"])==file["sha256"]==validation["sha256"]
        for plate,result in zip(file["plates"],validation["plates"],strict=True):
            assert result["gcode_bytes"]>0 and not result["warnings"]
            assert result["objects"]==plate["printed_pieces"] and result["plate"]==plate["plate"]
            for file_name,checksum in zip(plate["source_stls"],plate["source_sha256"],strict=True):
                assert digest(ROOT/file_name)==checksum
            counts[plate["part_id"]]+=plate["printed_pieces"]
    return counts


def main(**kwargs):
    kwargs.setdefault("root",ROOT)
    root=kwargs["root"]
    pages=[root/"README.md",root/"README_AI.md",root/"TOOLS.md",root/"output/main/README.md"]
    pages.extend((root/"navigation_oobb").rglob("README.md"))
    combined=check_prints(root/"output/main")
    counts=Counter()
    total=0
    for key,folder,record in records(root=root):
        pages.extend([folder/"README.md",folder/"README_AI.md",folder/"assembly/ASSEMBLY.md"])
        pages.extend(folder.glob("part_*/README.md"))
        assert viewer_url(key) in (folder/"README.md").read_text(encoding="utf-8")
        quantity=1 if record["construction"]["mode"] in ("block","stand") else 2
        assert check_prints(folder)=={key:quantity}
        counts[key]=quantity
        parent=digest(folder/"3dpr.stl")
        assembly=folder/"assembly"
        guide=json.loads((assembly/"assembly_manifest.json").read_bytes())
        assert guide["source_sha256"]["holder_stl"]==parent
        assert guide["printed_piece_count"]==quantity
        validation=json.loads((assembly/"validation.json").read_bytes())
        html=assembly/"assembly_instructions.html"
        pdf=html.with_suffix(".pdf")
        assert digest(html)==validation["html_sha256"] and digest(pdf)==validation["pdf_sha256"]
        data=json.loads(html.read_text(encoding="utf-8").split('<script id="viewer-data" type="application/json">',1)[1].split("</script>",1)[0])
        for path,download in zip((pdf,assembly/"parts.csv"),data["downloads"],strict=True):
            assert path.name==download["name"] and path.read_bytes()==base64.b64decode(download["base64"],validate=True)
        with fitz.open(pdf) as book:
            assert len(book)==len(data["slides"])==len(guide["book_pages"]) and len(book)%4==0
            assert data["start"]=="page-01"
            assert [p["kind"] for p in data["slides"][:4]]==["cover","details","parts","instructions"]
            total+=len(book)
            expected={guide["parts"][k]["direct_url"] for k in guide["printed_keys"]}
            assert len(expected)==quantity and expected.issubset({l["uri"] for l in book[2].get_links()})
            assert expected.issubset({l["uri"] for i,p in enumerate(data["slides"]) if p["kind"]=="instructions" for l in book[i].get_links()})
        if quantity==2:
            rows=json.loads((folder/"pieces.json").read_bytes())
            assert [r["role"] for r in rows]==["rear","front"]
            for row in rows:
                leaf=folder/row["folder"]
                assert yaml.safe_load((leaf/"piece.yaml").read_bytes())==row
                assert parent==row["source_sha256"] and digest(leaf/"3dpr.stl")==row["stl_sha256"]
    assert combined==counts
    links=0
    for page in pages:
        body=re.sub(r"```yaml.*?```","",page.read_text(encoding="utf-8"),flags=re.S)
        for target in re.findall(r"\]\(([^)]+)\)",body):
            if target.startswith(("https://","http://","#")):
                continue
            assert (page.parent/unquote(target.split("#")[0])).exists(),(page,target)
            links+=1
    print(f"Checked {len(counts)} guides, {total} pages, {sum(counts.values())} prints and {links} local links.")


if __name__=="__main__":
    main()
