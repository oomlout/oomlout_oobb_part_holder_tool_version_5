"""Rebuild holder books from matching CAD views and refresh the catalogue."""
import argparse
import json
from holder_catalogue import records
from holder_assembly import publish_book
from working_guide import dry_fit


def main(**kwargs):
    kwargs.setdefault("filter","")
    kwargs.setdefault("pieces",True)
    kwargs.setdefault("navigation",True)
    if kwargs["pieces"]:
        import working_pieces
        working_pieces.main(filter=kwargs["filter"])
    for key,folder,part in records(filter=kwargs["filter"]):
        print(key,flush=True)
        output=folder/"assembly"
        if not part.get("assembly_details"):
            dry_fit(folder=folder,part=part)
            continue
        previous=json.loads((output/"assembly_manifest.json").read_bytes())
        publish_book(folder=folder,part=part,output=output,previous=previous,fit=previous["fit_check"])
    if kwargs["navigation"]:
        from holder_navigation import publish_catalogue
        publish_catalogue()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--filter",default="")
    main(**vars(parser.parse_args()))
    import working_showcase
    working_showcase.main()
