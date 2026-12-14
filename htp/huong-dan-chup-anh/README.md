# Ảnh trước / sau cho thợ

Three images, one per door type, each with the before photo on the left and the after photo on the right, taken from the
same spot: `truoc-sau-cua-cuon.jpg`, `truoc-sau-cua-keo.jpg`, `truoc-sau-nhom-kinh.jpg` (1740x1152). They go to the
installers on Zalo to show the angle and framing. No text on them: Hughie wanted the photos alone, not written guidance
(2026-12-09).

- **What the photos show:** portrait 3:4 (the phone's default photo mode), 1x lens, phone level at chest height, standing
  at the door's centre far enough back to show the whole door with wall on both sides; site cleaned and nobody in frame
  for the after shot. Portrait 3:4 is what the team already shoots: 235 of 256 photos in `htp/cong-trinh/projects/` are
  portrait, 213 of them 3:4 (counted 2026-12-09).
- **Rebuild:** `python make.py` pastes `anh/<loai>-truoc.jpg` and `anh/<loai>-sau.jpg` side by side.
- **Private page:** `index.html` shows the three images, published at https://claude.ai/artifact/9nmvtnZiLeB8AZDydFsvfb
  (owner only; republish with `publish_files` after a rebuild).
- **The photos are AI-made** (Google Flow, Nano Banana 3, 3:4, account hitsu9703) and carry no label: keep them out of
  `htp/content-machine/inbox/` and never post them as real HTP jobs. Method: generate the after shot, then open it in Flow, press
  "Chỉnh sửa", select the door object and ask for the before version, so both share one camera position (outside the door
  area the pairs differ by 2-6 grey levels of 255). Cửa kéo used the real job photo
  `htp/cong-trinh/projects/p23-keo-xanh-vlxd-linh/m057.jpg` as the door-design reference.

## Prompts

**cua-cuon-sau**

Create one photorealistic image, portrait 3:4.

It must look like an ordinary smartphone photo taken by an installer right after finishing the job: a brand-new aluminium roller shutter, fully closed, on the ground-floor front of a two-storey Vietnamese tube house (nhà phố) in Cần Thơ, Mekong Delta. The shutter fills the whole opening (about 4 m wide, 3.2 m high): horizontal cream-coloured aluminium slats with rows of small oblong ventilation slots, slim side guide rails, the roller box housing visible at the top under the first-floor slab, and the bottom bar resting on a clean tiled porch floor. Light grey painted walls; the first-floor balcony with a simple railing at the top of the frame.

Camera: phone main 1x lens, held upright at chest height, standing in the street directly in front of the centre of the shutter, about 6 m back. Camera perfectly level and square to the facade: all vertical lines straight and parallel, no tilt, no keystone, no fisheye. The whole shutter is in frame from the floor to the roller box, with a band of wall visible on both sides and above it, and a strip of floor and street in front.

Light: soft overcast daylight, even exposure, no harsh shadows.

The site is clean: no people, no tools, no ladders, no packaging, no rubbish, no vehicles in front of the door. No text, signs, logos or watermarks anywhere.

**cua-cuon-truoc** (sent to the Flow agent right after the shot above)

Now edit the image you just made (use it as the base, do not create a new scene). Make it the BEFORE photo of the same job: the same camera position, framing, building, walls, balcony, tiles, street and light, aligned exactly. Change only the door: replace the new cream shutter, its rails and its roller box with the OLD door that is about to be removed: an old steel roller shutter of the same size in faded, peeling grey paint, with rust streaks, a few dented slats, a dirty bent bottom bar and an old rusty roller box. Still no people, no tools, no text.

**cua-keo-sau** (m057.jpg attached)

Create a NEW photorealistic image (a new scene, not an edit of the earlier photos), portrait 3:4. Use the attached photo m057.jpg only as the reference for the door design: copy its folding grille door (same vertical bars, same diamond lattice, same dark green colour, two leaves meeting at a centre post) and nothing else from that photo.

It must look like an ordinary smartphone photo taken by an installer right after finishing the job: a brand-new Taiwan-style folding steel grille door (cửa kéo) pulled fully closed across the ground-floor shop front of a Vietnamese tube house in Cần Thơ. The opening is about 3.6 m wide and 3 m high; the door fills it completely, running in a steel track at the top and a floor track at the bottom. Behind the grille the empty shop interior is dim and tidy. White ceramic-tiled facade around the opening, a tiled front step, and part of the first-floor facade at the top of the frame.

Camera: phone main 1x lens, held upright at chest height, standing in the street directly in front of the centre of the door, about 6 m back. Camera perfectly level and square to the facade: all vertical lines straight and parallel, no tilt, no keystone, no fisheye. The whole door is in frame from the floor track to the top track, with a band of wall visible on both sides and above it, and a strip of floor and street in front.

Light: soft overcast daylight, even exposure, no harsh shadows.

The site is clean: no people, no tools, no ladders, no packaging, no rubbish, no vehicles, no plants in front of the door. No text, signs, logos or watermarks anywhere.

**cua-keo-truoc** (Flow edit box, "Folding gate" object selected)

Make this the BEFORE photo of the same job. Remove the folding grille door completely, with its centre post and its top and bottom tracks, leaving the bare empty opening. Through the opening we now see the unfinished, empty ground-floor room behind: bare grey concrete floor, plain grey plastered walls, dim light, nothing inside. Keep everything else exactly the same: camera position, framing, tiled facade, step, pavement, street and light. No people, no tools, no text.

**nhom-kinh-sau**

Create a NEW photorealistic image (a new scene, not an edit of the earlier photos), portrait 3:4, without using any reference image.

It must look like an ordinary smartphone photo taken by an installer right after finishing the job: a brand-new four-leaf aluminium-framed glass door (cửa nhôm kính 4 cánh, Xingfa-style profiles), closed, set in the ground-floor front opening of a modern two-storey Vietnamese townhouse in Cần Thơ. The door is about 3.2 m wide and 2.7 m high, with a fixed glass transom panel across the top, matte dark grey (graphite) powder-coated aluminium frames, clear tempered glass, and slim vertical pull handles on the two middle leaves. The glass is clean and the lights are on inside, so we see through the glass into an empty, freshly finished room (light tiled floor, white walls) instead of reflections. White painted facade, a granite threshold, a tiled porch with one step down to the street, and part of the first-floor balcony at the top of the frame.

Camera: phone main 1x lens, held upright at chest height, standing in front of the centre of the door, about 6 m back. Camera perfectly level and square to the facade: all vertical lines straight and parallel, no tilt, no keystone, no fisheye. The whole door is in frame including the transom, with a band of wall visible on both sides and above it, and a strip of floor and street in front.

Light: soft overcast daylight, even exposure, no harsh shadows.

The site is clean: no people, no tools, no ladders, no packaging, no rubbish, no vehicles, no reflection of the photographer in the glass. No text, signs, logos or watermarks anywhere.

**nhom-kinh-truoc** (Flow edit box, "Glass door" object selected)

Make this the BEFORE photo of the same job. Remove the aluminium glass door, its transom and its whole frame, leaving the bare rough opening in the wall with plain plastered edges. Through the opening we see the same empty room behind, lights off, with bare grey cement floor and walls not yet finished. Keep everything else exactly the same: camera position, framing, facade, balcony, porch, steps, street and light. No people, no tools, no text.
