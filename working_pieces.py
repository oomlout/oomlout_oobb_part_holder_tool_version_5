"""Index actual printer plate bodies, retaining repeats, handedness and plate order."""
from collections import defaultdict
import shutil
import numpy as np
import trimesh
import yaml
from holder_catalogue import records
from working_project_summary import build_plates
from working_piece_views import view, DARK, LIGHT
import working_printed_pieces as printed


def main(**kwargs):
    kwargs.setdefault("filter","")
    plates=defaultdict(list)
    for plate in build_plates(filter=kwargs["filter"]):
        plates[plate.part_id].append(plate)
    for key,folder,part in records(filter=kwargs["filter"]):
        mode=part["construction"]["mode"]
        if mode in ("stand","block"):
            continue
        specs=[]
        meshes=[]
        for plate_number,plate in enumerate(plates[key],1):
            for label,body in plate.pieces:
                index=len(specs)+1
                specs.append(dict(index=index,role="rear" if index==1 else "front",
                                  name="Rear half" if index==1 else "Front half",plate=plate_number))
                meshes.append(body)
        if len(meshes)!=2:
            raise ValueError(f"Expected two halves for {key}")
        rows=printed.describe(folder,specs)
        for row,mesh in zip(rows,meshes,strict=True):
            leaf=folder/row["folder"]
            leaf.mkdir(exist_ok=True)
            origin=mesh.bounds.mean(axis=0)
            origin[2]=mesh.bounds[0,2]
            mesh.apply_translation(-origin)
            if mode=="repeat_half" and row["index"]==2 and not part["construction"]["mirror_second_print_x"]:
                shutil.copyfile(folder/"part_1/3dpr.stl",leaf/"3dpr.stl")
            else:
                mesh.export(leaf/"3dpr.stl")
            exported=trimesh.load_mesh(leaf/"3dpr.stl")
            if not np.allclose(exported.triangles,mesh.triangles,atol=.00001):
                raise ValueError(f"Plate mismatch in {leaf}")
            row.update(source_sha256=printed.digest(folder/"3dpr.stl"),
                       stl_sha256=printed.digest(leaf/"3dpr.stl"),construction=mode)
            (leaf/"piece.yaml").write_text(yaml.safe_dump(row,sort_keys=False),encoding="utf-8")
            (leaf/"3dpr.scad").write_text('// Print coordinates in mm. Edit the parent profile for geometry changes.\nimport("3dpr.stl");\n',encoding="utf-8")
            view(objects=[(mesh,DARK if row["index"]==1 else LIGHT)],path=leaf/"3dpr.png",size=600)
        if mode=="repeat_half" and not part["construction"]["mirror_second_print_x"]:
            if rows[0]["stl_sha256"]!=rows[1]["stl_sha256"]:
                raise ValueError(f"Repeated halves differ for {key}")
        printed.write_exports(folder,rows)


if __name__=="__main__":
    main()
