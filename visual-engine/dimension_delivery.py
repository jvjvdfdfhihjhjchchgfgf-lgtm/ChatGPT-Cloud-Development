"""Dimension-guided concept proposals with explicit matching evidence."""
from dimension_engine import candidates, resolve_dimension
from asset_engine import compile_concept

ROLE_BY_DIMENSION = {
    "identity": "structure", "form": "structure", "proportion": "structure",
    "silhouette": "structure", "geometry": "structure", "internal_structure": "structure",
    "surface": "material", "material": "material", "craft": "material", "craft_detail": "material",
    "color": "lighting", "spectrum": "lighting", "light": "lighting", "shadow": "lighting", "optics": "lighting",
    "space": "space", "scale": "space", "composition": "space", "viewpoint": "space",
    "lens": "space", "depth_of_field": "space", "motion": "structure", "time_state": "space",
    "environment": "space", "atmosphere": "space", "mood": "lighting", "narrative": "space",
    "cultural_semantics": "structure", "style": "material", "physical_constraints": "structure",
    "visual_hierarchy": "space", "commercial_use": "space", "audience": "space",
    "output_medium": "space", "novelty": "structure", "negative_constraints": "structure",
}


def deliver(subject, dimension, profile="poster", count=5):
    canonical = resolve_dimension(dimension)
    matches=candidates(subject,canonical,count)
    role=ROLE_BY_DIMENSION[canonical]
    outputs=[]
    for m in matches:
        c=compile_concept({"subject":subject,role:m["secondary"]},profile)
        outputs.append({"match":m,"concept":c})
    return {"subject":subject,"dimension":canonical,"requested_dimension":dimension,
            "requested":count,"produced":len(outputs),"variants":outputs,
            "notice":"词汇维度匹配；未验证语义兼容、原创性或审美质量。"}
if __name__=="__main__":
    import argparse,json
    from dimension_engine import DIMENSIONS
    from compiler import PROFILES
    p=argparse.ArgumentParser()
    p.add_argument("--subject",required=True)
    p.add_argument("--dimension",choices=DIMENSIONS,required=True)
    p.add_argument("--profile",choices=PROFILES,default="poster")
    p.add_argument("--count",type=int,default=5)
    a=p.parse_args()
    try: print(json.dumps(deliver(a.subject,a.dimension,a.profile,a.count),ensure_ascii=False,indent=2))
    except ValueError as e: p.error(str(e))
