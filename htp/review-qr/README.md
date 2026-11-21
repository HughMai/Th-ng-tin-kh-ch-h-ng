# HTP — QR đánh giá Google

Assets for collecting Google reviews for Hưng Thành Phát.

## The two links, and why they differ

| | `qr-app.*` **(used on the cards)** | `qr-composer.*` |
|---|---|---|
| URL | `https://maps.google.com/?cid=12813694263297788443` | `https://g.page/r/CRtKU-gKY9OxEAI/review` |
| iPhone | Opens **Google Maps app** — already signed in | Opens Safari → **sign-in wall** |
| Android | Opens Google Maps app | Opens Google Maps app |
| Lands on | HTP's place page → tap the star row | Review composer directly |
| Taps to review | ~2 | 1 (if already signed in) |

`qr-app` is the default because a sign-in wall loses the review outright, while two
extra taps loses very few people.

### Why `g.page` can't open the app on iPhone

iOS only hands a link to an app if the domain publishes an Apple App Site
Association file claiming it. Checked directly:

```
g.page             -> no AASA          -> always Safari
search.google.com  -> no AASA          -> always Safari   (g.page redirects here)
maps.google.com    -> claims "/"       -> opens Maps app  <- what qr-app uses
maps.app.goo.gl    -> claims "/*"      -> opens Maps app
www.google.com     -> claims /maps/place/*, /maps/search/*, /maps/reviews/*
```

Android is different: `search.google.com` *is* claimed by
`com.google.android.apps.maps`, which is why the old link already worked there.

There is no public deep link that opens the **review composer inside the iOS app** —
Google only exposes that on the web. The choice above is the real trade-off.

## Identifiers

- Place ID — `ChIJB2qp9kaJoDERG0pT6Apj07E`
- CID — `12813694263297788443` (hex `0xb1d3630ae8534a1b`)

## Files

| File | Use |
|---|---|
| `print-cards.html` | Open in Edge → Ctrl+P → **A4, margins None, Background graphics ON**. Page 1 = 4× A6 hand-out cards, page 2 = full-page counter/door sign. |
| `qr-app.svg` | Vector for the print shop, decals, banners. |
| `qr-app-print.png` | 2460px raster if the printer won't take SVG. |
| `qr-app-web.png` | 656px — Zalo, invoices, Facebook. |
| `qr-composer.*` | Backup set pointing at the direct composer link. |

## Backup link, if `?cid=` ever misbehaves

`https://www.google.com/maps/place/?q=place_id:ChIJB2qp9kaJoDERG0pT6Apj07E`
— Google's documented canonical place URL, also on a Maps-claimed path.

## NFC tag

Write the **same `qr-app` link** (`https://maps.google.com/?cid=12813694263297788443`)
as a single URL/URI record. iOS NFC background reading honours universal links, so on
iPhone the banner tap goes to the Maps app (signed in), not Safari. Android opens Maps too.

- Tag: NTAG213 or NTAG215 (any phone reads these). On-metal tag if it goes on a door/frame.
- Write with the free **NFC Tools** app → Write → Add a record → URL/URI → Write → tap tag.
- After testing, **lock the tag** (NFC Tools → Other → Lock tag) so nobody can rewrite it.
- iPhone XS or newer reads with screen unlocked, no app needed. Older iPhones need Control Center → NFC reader.

## Regenerating

```
pip install segno
python -c "import segno; segno.make('<url>', error='m').save('qr.svg', scale=10, border=4)"
```

## Not yet verified

- Real iPhone scan (no iOS device available here — association files confirm the
  hand-off is *possible*, not that it fired).
- Zalo's built-in QR scanner. Zalo opens links in its own webview, and webviews
  commonly block app hand-off. If it stays in the webview, tell customers to use
  the phone camera instead, or use Zalo's "mở bằng trình duyệt" option.
