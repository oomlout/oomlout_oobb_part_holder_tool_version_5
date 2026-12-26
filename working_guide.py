"""Publish the two holder halves separately in each parts list and step."""
from collections import Counter
import csv
import io
import json
import shutil
from holder_catalogue import write_file,viewer_url
from working_printed_pieces import book_part,digest
from presentation import assembly_booklet,assembly_viewer

BASE="https://github.com/oomlout/oomlout_oobb_part_holder_tool_version_5"


def finish(**kwargs):
    output=kwargs["output"]
    folder=kwargs["folder"]
    data=kwargs["data"]
    url=BASE+"/tree/main/parts/"+folder.name
    data["book"]["holder_url"]=url
    parts=data["parts"]
    if parts["holder"]["quantity"]==2:
        rows=json.loads((folder/"pieces.json").read_bytes())
        if [r["role"] for r in rows]!=["rear","front"]:
            raise ValueError(f"Check indexed halves in {folder}")
        del parts["holder"]
        indexed={}
        for row in rows:
            if row["source_sha256"]!=digest(folder/"3dpr.stl"):
                raise ValueError(f"Regenerate indexed halves for {folder.name}")
            value=book_part(row,BASE)
            value["direct_url"]=value["identity_source"]
            indexed[row["role"]]=value
            shutil.copyfile(folder/row["folder"]/"3dpr.png",output/"render/raw"/("part_"+row["role"]+".png"))
        data["printed_keys"]=list(indexed)
        data["parts"]={**indexed,**parts}
        next_half=iter(indexed)
        for step in data["steps"]:
            step["add"]=[next(next_half) if item=="holder" else item for item in step["add"]]
            step["loose_parts"]=dict(Counter(step["add"]))
    else:
        from oomp_labels import printed_codes
        alpha=printed_codes(dict(id=folder.name))[0]
        parts["holder"].update(direct_url=url,identity_source=url,md5_6_alpha=alpha,
                               short_label="oom.lt/a/"+alpha,short_url="https://oom.lt/a/"+alpha)
    inventory=io.StringIO(newline="")
    writer=csv.writer(inventory,lineterminator="\n")
    writer.writerow(["item","id","quantity","source","short_url"])
    for item in data["parts"].values():
        writer.writerow([item["name"],item["id"],item["quantity"],item.get("identity_source",""),item.get("short_url","")])
    if Counter(key for s in data["steps"] for key in s["add"])!={k:p["quantity"] for k,p in data["parts"].items()}:
        raise ValueError("Incorrect quantity in assembly instructions")
    write_file(output/"parts.csv",inventory.getvalue())
    assembly_booklet.publish(output=output,data=data)
    assembly_booklet.review_outputs(output=output,data=data)
    assembly_viewer.publish(output=output,data=data)


def dry_fit(**kwargs):
    """Use only the real production geometry when a tool reference is unavailable."""
    import trimesh
    from holder_layers import assembled_layers
    from working_piece_views import dry_views
    from working_oomp_populate import get_book_style, get_dry_fit_steps
    folder=kwargs["folder"]
    p=kwargs["part"]
    if p["construction"]["mode"]!="repeat_half":
        raise ValueError(f"Supply a loading recipe for {folder.name}")
    output=folder/"assembly"
    layers=assembled_layers(mesh=trimesh.load_mesh(folder/"3dpr.stl"),construction=p["construction"])
    if abs(layers[0].bounds[1,2]-layers[1].bounds[0,2])>.001:
        raise ValueError(f"Check mating faces for {folder.name}")
    dry_views(layers=layers,raw=output/"render/raw")
    title=p["title"]+" holder"
    steps=get_dry_fit_steps()
    details=[f'{p["width"]} × {p["height"]} grid. Print two {p["depth"]/2:g} mm halves from the supplied project. The assembled depth is {p["depth"]:g} mm.']
    details.extend(f'{s["number"]}. {s["action"]}' for s in steps)
    details.append("Holder geometry only. Tool fit, mounting and retention are unverified. Mounting hardware is separate.")
    book=dict(cover_title=title,cover_subtitle="Joining the two printed halves",project_name="OOBB / Tool holders",
              project_url=BASE,details_title="Dry fit before mounting",details=details,summary_title="Printed halves",
              hardware_title="Tools",summary_view="book_cover",signature_pages=4,summary_step=True,
              logo_svg="source_file/tool_models/oomlout-LOGO-unshaded-vector.svg",logo_symbol_subpaths=3)
    data=dict(configuration_title=title,book=book,style=get_book_style(),steps=steps,
              physical_item_count=2,printed_keys=["holder"],parts={"holder":{"quantity":2}},
              source_sha256={"holder_stl":digest(folder/"3dpr.stl")},fit_check={"physical_fit":"Unverified. Holder only."})
    finish(folder=folder,output=output,data=data)
    write_file(output/"ASSEMBLY.md",f'# {title}\n\n[Viewer]({viewer_url(p["id"])}) · [PDF](assembly_instructions.pdf) · [Parts](parts.csv)\n\n'+"\n\n".join(details)+"\n")
