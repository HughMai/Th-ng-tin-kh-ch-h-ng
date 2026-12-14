"""Scene renders for the nhôm kính configurator (Hughie 03/12: hyper-realistic, from the garden looking in).

canh-nen       the base scene: an edit of Hughie's reference living-room photo, turned round so the
               camera stands in the garden and looks in through the default door (di-quay-4, xám ghi, kính trong).
<type>.xam-ghi.trong   every other type, an edit of the base, so camera, garden and room stay put.
<type>.<color>.<glass> colour and glass variants, edits of that type's render (demo set for now).
Close-ups for the new options are edits of the earlier close-up bases (gen_nk.py).
"""
import gen_nk

KEEP = (" Keep the garden, the plants, the terrace, the facade, the canopy, the living room seen through the glass,"
        " the lighting, the camera position and the framing exactly the same. Frames stay matte dark grey (graphite)"
        " aluminium and the glass stays clear. No text, no logos, no watermarks.")
DOOR = "Edit this photo: replace only the door in the opening with {d}. Resize the opening to fit it; any space left becomes the same smooth warm-white wall."
WINDOW = ("Edit this photo: fill the whole door opening with the same smooth warm-white wall, and set into that wall,"
          " centred, {d}, its sill about 0.9 m above the terrace, with the same living room visible through it.")

EDITS = {
    "canh-nen": ("ref-phong-khach",
        "Use this photo only as the reference for the interior and the garden: the same calm living room (light linen sofa on oak legs,"
        " low oak coffee table with a small bowl and a rattan tray, large light-grey porcelain floor tiles, sheer white linen curtains)"
        " and the same lush tropical garden. Create a new photorealistic architectural photograph, LANDSCAPE 4:3 (wider than tall),"
        " taken from OUTSIDE, standing in that garden and looking straight at the house and into this living room through its glass door."
        " Camera at eye level about 1.5 m high, about 7 m from the house, straight-on and centred, natural 35 mm perspective,"
        " soft late-afternoon daylight, interior lights on. The house front is smooth warm-white render under a slim flat concrete canopy."
        " Centred in the facade is one wide opening, about 3.2 m wide and 2.9 m tall, holding a 4-leaf aluminium glass swing door:"
        " four tall leaves in matte dark grey (graphite) aluminium frames with clear glass, a fixed clear glass transom across the top,"
        " slim black lever handles on the two middle leaves, the door closed. The glass is clear with only faint reflections,"
        " so the living room behind it is clearly visible. In front: a light stone terrace and a strip of lawn; tropical plants"
        " (monstera, areca palms, heliconia, ferns) frame the left and right edges and the bottom corners, but nothing covers the door"
        " or the wall around it: the whole door and about half a metre of wall on every side are fully visible."
        " No people, no text, no letters, no numbers, no logos, no watermarks."),
}

TYPES = {  # id: (door | window | wall, description)
    "di-quay-2": ("door", "a 2-leaf aluminium glass swing door about 1.6 m wide and 2.7 m tall: two leaves meeting in the middle with slim black lever handles, a fixed clear glass transom on top"),
    "di-quay-1": ("door", "a single-leaf aluminium glass swing door about 0.95 m wide and 2.6 m tall with a slim black lever handle on the right, a fixed clear glass transom on top"),
    "di-truot": ("door", "a 4-panel aluminium glass sliding door about 3.2 m wide and 2.6 m tall: two fixed outer panels and two sliding middle panels on a low bottom track, slim vertical pull handles where the sliding panels meet"),
    "di-xep": ("door", "an aluminium glass bi-fold door about 3.6 m wide and 2.6 m tall: four narrow leaves hinged together that fold to one side, here closed in a straight line, a slim black lever handle on the rightmost leaf"),
    "di-truot-quay": ("door", "a 4-panel aluminium slide-and-turn glass door about 3.6 m wide and 2.6 m tall: four leaves that slide to the left jamb and then swing open, here closed in a straight line, a black lever handle on the rightmost leaf"),
    "di-slim": ("door", "a minimalist slim-frame aluminium sliding glass door about 2.4 m wide and 2.6 m tall: one fixed and one sliding panel with ultra-thin dark grey frames (about 2 cm sightlines), no visible bottom track, a slim recessed pull"),
    "kinh-ban-le-san": ("door", "a frameless 10 mm clear tempered glass double entrance door about 1.8 m wide and 2.7 m tall with no aluminium frame: polished stainless patch fittings at the top and bottom corners of each leaf, long vertical stainless H-shaped pull handles near the meeting edges, a frameless glass transom above held by small stainless clamps"),
    "kinh-truot": ("door", "a frameless clear tempered glass sliding door about 2.0 m wide and 2.4 m tall: one fixed glass panel and one sliding glass panel hanging from a brushed stainless top rail on two roller hangers, no aluminium frame and no hinges, a long vertical stainless pull handle"),
    "di-vom-2": ("door", "a 2-leaf aluminium glass swing door about 1.6 m wide, its leaves about 2.4 m tall, topped by a semicircular fixed clear glass fanlight (a half-round arch) in curved aluminium, so the whole door is round-topped; slim black lever handles"),
    "di-vom-4": ("door", "a 4-leaf aluminium glass swing door about 3.2 m wide and 2.5 m tall to the top of the leaves, topped by a low segmental arch of fixed clear glass in curved aluminium (a gentle curve rising about 40 cm), so the door has a softly arched top; slim black lever handles on the middle leaves"),
    "vach": ("wall", "Edit this photo: replace only the door with a fixed aluminium-framed glass wall filling the whole opening, about 3.0 m wide and 2.8 m tall: three tall fixed clear panes with a row of fixed transom panes above, no opening leaves and no handles."),
    "so-quay-2": ("window", "a 2-leaf aluminium casement window about 1.3 m wide and 1.3 m tall, the two leaves meeting in the middle, small black handles"),
    "so-quay-1": ("window", "a single-leaf aluminium casement window about 0.7 m wide and 1.3 m tall with a small black handle"),
    "so-quay-4": ("window", "a wide 4-leaf aluminium casement window about 2.4 m wide and 1.4 m tall, small black handles"),
    "so-truot-2": ("window", "a 2-panel aluminium sliding window about 1.6 m wide and 1.3 m tall, the two panels overlapping in the middle with slim pull handles"),
    "so-hat-2": ("window", "a 2-leaf aluminium top-hung (awning) window about 1.4 m wide and 1.0 m tall, both sashes hinged at the top and pushed slightly open outward at the bottom"),
    "so-hat-1": ("window", "a single top-hung (awning) aluminium window about 0.8 m wide and 0.9 m tall, the sash pushed slightly open outward at the bottom"),
    "so-vom-2": ("window", "a 2-leaf aluminium casement window about 1.2 m wide, its leaves about 1.3 m tall, topped by a semicircular fixed glass fanlight in curved aluminium, so the window is round-topped"),
    "so-vom-co-dinh": ("window", "a fixed aluminium glass window about 1.6 m wide and 1.4 m tall with a softly arched top (a low segmental arch), divided into three fixed panes"),
}
for tid, (kind, d) in TYPES.items():
    color = "inox" if tid.startswith("kinh-") else "xam-ghi"
    prompt = d if kind == "wall" else (DOOR if kind == "door" else WINDOW).format(d=d)
    keep = KEEP.replace("Frames stay matte dark grey (graphite) aluminium and the glass stays clear.", "The glass stays clear.") if tid.startswith("kinh-") else KEEP
    EDITS[f"{tid}.{color}.trong"] = ("canh-nen", prompt + keep)

# Colour and glass variants of the default door: what the batch would make for every type.
VKEEP = " Keep the door's design, the garden, the facade, the living room behind, the lighting, the camera and the framing exactly the same. No text."
COLORS = {
    "den": "matte black powder coat",
    "trang-su": "glossy porcelain white powder coat",
    "nau-cafe": "dark coffee-brown powder coat",
    "van-go": "a realistic warm medium-brown oak wood-grain finish printed on the aluminium, the grain running along each profile",
}
GLASS = {
    "mo": "frosted sandblasted glass: an even milky translucent surface through which the room shows only as soft, blurred shapes and warm light",
    "soc": "reeded (fluted) patterned glass: narrow vertical ribs across every pane, the room behind broken into soft vertical stripes",
    "hoa-dong": "insulated double glazing with an ornate brass (copper-gold) decorative floral and scroll pattern sealed between the two clear panes, a symmetric classical motif centred in each pane, the room visible through the clear parts",
}
for c, d in COLORS.items():
    EDITS[f"di-quay-4.{c}.trong"] = ("canh-nen", f"Edit this photo: change only the colour of the door's aluminium frames to {d}." + VKEEP)
for g, d in GLASS.items():
    EDITS[f"di-quay-4.xam-ghi.{g}"] = ("canh-nen", f"Edit this photo: replace only the clear glass of the door and its transom with {d}." + VKEEP)
# The other colours with those glass looks, each an edit of that colour's render: the default door can then be
# recoloured and reglazed without leaving the photos.
for c in COLORS:
    for g, d in GLASS.items():
        EDITS[f"di-quay-4.{c}.{g}"] = (f"di-quay-4.{c}.trong", f"Edit this photo: replace only the clear glass of the door and its transom with {d}." + VKEEP)
# Gemini refused the glass edit of the white door twice on 04/12 ("chỉ là một mô hình ngôn ngữ"); recolour the
# hoa-đồng door instead.
EDITS["di-quay-4.trang-su.hoa-dong"] = ("di-quay-4.xam-ghi.hoa-dong", f"Edit this photo: change only the colour of the door's aluminium frames to {COLORS['trang-su']}." + VKEEP)

# The rest of the configurator's grid (Hughie 04/12: "make images for the rest"), in the order a visitor meets it:
# 1. the default door's other glass looks, 2. every type in every colour (clear glass), 3. every type's glass
# looks, the commonest glass first. A colour is an edit of the type's xám ghi (or inox) render, a glass an edit of
# that colour's render. setdefault keeps the prompt of every render that already exists.
SCENE_GLASS = {
    **GLASS,
    "xam-khoi": "smoky grey tinted glass: still see-through but darker and grey, the room behind visible but dimmer",
    "tra": "bronze tinted glass: still see-through, with a warm tea-brown tint over the room behind",
    "phan-quang": "mirror-coated reflective solar glass: in this daylight every pane works almost like a mirror, reflecting the garden and the sky, the room behind only just visible through the reflection",
    "giot-nuoc": "patterned glass with a raindrop texture: small irregular droplet-shaped bumps across every pane, the room behind distorted and blurred",
    "caro": "patterned glass with a small square grid texture: a regular grid of small raised squares across every pane, the room behind broken into a soft mosaic",
    "gon-song": "rippled 'water wave' patterned glass with a strong, clearly visible texture: bold irregular horizontal waves pressed into every pane, the room behind distorted into wavy, broken shapes",
    "bong-hoa": "frosted glass with a floral pattern: a repeating pattern of small flowers and leaves in clear glass on an even frosted background",
    "nan-dong": "insulated double glazing with slim brass-coloured decorative bars sealed between the panes, forming a neat grid of rectangles with a diamond in the centre of each pane, the room visible through the clear glass",
}
GLASS_ORDER = ["mo", "xam-khoi", "tra", "phan-quang", "soc", "hoa-dong", "bong-hoa", "giot-nuoc", "caro", "gon-song", "nan-dong"]
FITTINGS = {"den": "matte black", "vang": "polished brass gold"}  # the frameless doors' hardware finishes after inox


def _frameless(tid):
    return tid.startswith("kinh-")


def _thing(tid):
    return "glass wall" if tid == "vach" else "door" if tid == "di-quay-4" else TYPES[tid][0]


def _keep(tid):
    return VKEEP.replace("door's", f"{_thing(tid)}'s")


def _recolour(tid, c):
    if _frameless(tid):
        return ("Edit this photo: change only the finish of the frameless glass door's stainless steel hardware (its patch fittings,"
                f" clamps, top rail and pull handles) to {FITTINGS[c]}. The glass stays clear." + _keep(tid))
    return f"Edit this photo: change only the colour of the {_thing(tid)}'s aluminium frames to {COLORS[c]}." + _keep(tid)


def _reglaze(tid, g):
    if tid == "kinh-truot":
        return (f"Edit this photo: replace all clear glass across the ENTIRE doorway opening (both the fixed glass panel on the left and the sliding glass panel on the right, edge to edge from the left curtain to the right curtain, leaving NO clear unglazed area) with {SCENE_GLASS[g]}."
                " Keep the exact single vertical pull handle, the two roller hangers on the top rail, the garden, the facade, the living room behind, the lighting, the camera and the framing exactly the same. Do not add a second handle or extra rollers. No text.")
    where = "of the door and its transom" if tid == "di-quay-4" else f"in the {_thing(tid)}, every pane including any transom or fanlight,"
    return f"Edit this photo: replace only the clear glass {where} with {SCENE_GLASS[g]}." + _keep(tid)


def _colours(tid):
    return ["inox", *FITTINGS] if _frameless(tid) else ["xam-ghi", *COLORS]


for g in GLASS_ORDER:
    for c in _colours("di-quay-4"):  # the xám ghi default door's render is canh-nen itself
        base = "canh-nen" if c == "xam-ghi" else f"di-quay-4.{c}.trong"
        EDITS.setdefault(f"di-quay-4.{c}.{g}", (base, _reglaze("di-quay-4", g)))
for t in TYPES:
    for c in _colours(t)[1:]:
        EDITS.setdefault(f"{t}.{c}.trong", (f"{t}.{_colours(t)[0]}.trong", _recolour(t, c)))
for g in GLASS_ORDER:
    for t in TYPES:
        if _frameless(t) and g in ("hoa-dong", "nan-dong"):  # brass glass is kính hộp only; frameless doors don't take it
            continue
        for c in _colours(t):
            EDITS.setdefault(f"{t}.{c}.{g}", (f"{t}.{c}.trong", _reglaze(t, g)))

# Close-ups for the new options, matching the earlier close-up sets.
KK = gen_nk.KEEP_KINH
for name, glass in {
    "kinh-gon-song": "rippled 'water wave' patterned glass with a strong, clearly visible texture: bold irregular horizontal waves and ripples pressed into the whole pane, catching the light; the plant and chair behind are heavily distorted into wavy, broken shapes and are no longer sharp anywhere",
    "kinh-bong-hoa": "frosted glass with a floral pattern: a repeating pattern of small flowers and leaves in clear glass on an even frosted background",
    "kinh-hoa-dong": "insulated double glazing with an ornate brass (copper-gold) decorative floral and scroll pattern sealed between the two clear panes: thin brass-looking lines forming a symmetric classical motif across the pane, the plant and chair visible through the clear parts",
    "kinh-nan-dong": "insulated double glazing with slim brass-coloured decorative bars sealed between the panes, forming a neat grid of rectangles with a diamond in the centre; the plant and chair visible through the clear glass",
}.items():
    EDITS[name] = ("base-kinh", f"Edit this photo: replace only the clear glass with {glass}." + KK)

C = gen_nk.CLOSE
JOBS = {
    "pk-ban-le-3d": C + " A black 3D adjustable aluminium door hinge (barrel style, three knuckles) on the hinge side of a matte dark grey aluminium casement door and its frame, the door closed, clear glass. Straight-on.",
    "pk-ban-le-am": C + " The hinge edge of a matte dark grey aluminium casement door standing slightly open: a compact concealed hinge sits hidden inside the frame rebate and shows only through the gap; on the outer faces of the door and frame no hinge is visible at all, just a clean straight seam. Clear glass. Three-quarter view.",
    "pk-tay-co": C + " A black hydraulic door closer with its folding arm, mounted on the top rail of a matte dark grey aluminium glass door and on the frame above it. Straight-on.",
    "pk-luoi": C + " A matte dark grey aluminium casement window fitted with a pleated insect screen of fine grey mesh on the inside, the mesh drawn halfway across, the garden softly visible behind. Straight-on.",
}
