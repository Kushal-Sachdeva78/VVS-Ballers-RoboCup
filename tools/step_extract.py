"""Split part models out of a KiCad board STEP export (STEP AP214 written by OpenCASCADE).

KiCad's STEP exporter keeps every 3D model as its own product, in the model's own coordinates,
and places it with an assembly transform. This copies a product, with everything under it
(sub-assemblies, geometry, colours), into a standalone STEP file. Nothing is changed or added
except a new header, and the presentation and category lists trimmed to the copied items.

Usage, from the repository root:
  python -I tools/step_extract.py <board.step> <product name> <out.step> [<name> <out.step> ...]
For example, the board STEP exports are `PCB/*/*.step` and the models go to `PCB/3d-models/`.
"""
import re
import sys

src, pairs = sys.argv[1], list(zip(sys.argv[2::2], sys.argv[3::2]))
text = open(src, "r", encoding="latin-1").read()
schema = re.search(r"FILE_SCHEMA\s*\((.*?)\);", text, re.S).group(1)
data = text[text.index("DATA;") + 5:text.rindex("ENDSEC;")]
del text

STR = re.compile(r"'(?:[^']|'')*'")
raw, refs, kind = {}, {}, {}
for m in re.finditer(r"#(\d+)\s*=\s*(.*?);\s*(?=#\d+\s*=|$)", data, re.S):
    i, body = int(m.group(1)), m.group(2)
    raw[i] = body
    nostr = STR.sub("''", body)
    refs[i] = [int(x) for x in re.findall(r"#(\d+)", nostr)]
    head = nostr.lstrip()
    kind[i] = "COMPLEX" if head.startswith("(") else head.split("(")[0].strip()
del data
back = {}
for i, rs in refs.items():
    for r in rs:
        back.setdefault(r, []).append(i)


def name_of(i):
    m = re.match(r"\s*PRODUCT\s*\(\s*'((?:[^']|'')*)'", raw[i])
    return m.group(1).replace("''", "'") if m else None


def extract(product_name, out_path):
    prods = [i for i, k in kind.items() if k == "PRODUCT" and name_of(i) == product_name]
    if len(prods) != 1:
        sys.exit(f"expected one PRODUCT named {product_name!r}, found {len(prods)}")
    S, queue = set(), []

    def add(i):
        if i not in S:
            S.add(i)
            queue.append(i)

    add(prods[0])
    while queue:
        i = queue.pop()
        for r in refs[i]:                      # everything an included entity points at
            add(r)
        for j in back.get(i, []):              # entities that hang off an included one
            k, rj = kind[j], refs[j]
            if k == "PRODUCT_DEFINITION_FORMATION" and rj and rj[-1] == i:
                add(j)
            elif k == "PRODUCT_DEFINITION" and rj and rj[0] == i:
                add(j)
            elif k == "PRODUCT_DEFINITION_SHAPE" and rj and rj[-1] == i:
                add(j)                         # shape of a product definition, or of a child placement
            elif k == "SHAPE_DEFINITION_REPRESENTATION" and rj and rj[0] == i:
                add(j)
            elif k == "SHAPE_REPRESENTATION_RELATIONSHIP" and len(rj) >= 2 and i in rj[:2]:
                add(j)                         # plain link from a part's shape to its geometry
            elif k == "NEXT_ASSEMBLY_USAGE_OCCURRENCE" and len(rj) >= 2 and rj[0] == i:
                add(j)                         # a child used inside an included assembly
            elif k == "CONTEXT_DEPENDENT_SHAPE_REPRESENTATION" and len(rj) >= 2 and rj[1] == i:
                add(j)                         # the child's placement transform
            elif k == "STYLED_ITEM" and rj and rj[-1] == i:
                add(j)                         # colour of an included solid or face
            elif k == "OVER_RIDING_STYLED_ITEM" and len(rj) >= 2 and rj[-2] == i:
                add(j)                         # colour a placement gives an included solid or face

    # presentation lists and product categories, trimmed to what was copied
    next_id = max(raw) + 1
    extra = []
    for j, k in kind.items():
        if k == "MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION":
            items = [r for r in refs[j][:-1] if r in S]
            if items:
                ctx = refs[j][-1]
                stack = [ctx]
                while stack:                    # its context and units
                    c = stack.pop()
                    if c not in S:
                        S.add(c)
                        stack += refs[c]
                extra.append(f"#{next_id} = MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION("
                             f"'',({','.join('#%d' % r for r in items)}),#{ctx});")
                next_id += 1
        elif k == "PRODUCT_RELATED_PRODUCT_CATEGORY":
            items = [r for r in refs[j] if r in S]
            if items:
                m = re.match(r"\s*PRODUCT_RELATED_PRODUCT_CATEGORY\s*\(\s*('(?:[^']|'')*')\s*,\s*([^,]*?)\s*,",
                             raw[j])
                extra.append(f"#{next_id} = PRODUCT_RELATED_PRODUCT_CATEGORY({m.group(1)},{m.group(2)},"
                             f"({','.join('#%d' % r for r in items)}));")
                next_id += 1
        elif k == "APPLICATION_PROTOCOL_DEFINITION":
            S.add(j)
            S.update(refs[j])

    dangling = {r for i in S for r in refs[i] if r not in S}
    if dangling:
        sys.exit(f"unresolved references: {sorted(dangling)[:20]}")

    fname = out_path.replace("\\", "/").split("/")[-1]
    with open(out_path, "w", encoding="latin-1", newline="\n") as fh:
        fh.write("ISO-10303-21;\nHEADER;\n")
        fh.write(f"FILE_DESCRIPTION(('{product_name} split out of a KiCad board STEP export'),'2;1');\n")
        fh.write(f"FILE_NAME('{fname}','',(''),(''),'step_extract.py','','');\n")
        fh.write(f"FILE_SCHEMA({schema});\nENDSEC;\nDATA;\n")
        for i in sorted(S):
            fh.write(f"#{i} = {raw[i].strip()};\n")
        for e in extra:
            fh.write(e + "\n")
        fh.write("ENDSEC;\nEND-ISO-10303-21;\n")

    counts = {}
    for i in S:
        counts[kind[i]] = counts.get(kind[i], 0) + 1
    subs = sorted({name_of(i) for i in S if kind[i] == "PRODUCT"} - {product_name})
    print(f"{product_name}: {len(S)} entities, {counts.get('MANIFOLD_SOLID_BREP', 0)} solids, "
          f"{counts.get('ADVANCED_FACE', 0)} faces, {counts.get('STYLED_ITEM', 0)} styled items, "
          f"{counts.get('NEXT_ASSEMBLY_USAGE_OCCURRENCE', 0)} sub-parts placed"
          + (f", {len(subs)} sub-products" if subs else ""), flush=True)


for name, out in pairs:
    extract(name, out)
