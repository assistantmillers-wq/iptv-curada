#!/usr/bin/env python3
"""Gera playlist.m3u a partir do Famelack (streams testados), iptv-org (reserva) e Pluto TV."""
import json, re, html, urllib.request, urllib.parse, datetime

FL = "https://raw.githubusercontent.com/famelack/famelack-channels/main/tv/countries/{}.json"
IO = "https://raw.githubusercontent.com/iptv-org/iptv/master/streams/{}.m3u"
PL = "https://raw.githubusercontent.com/matthuisman/i.mjh.nz/master/PlutoTV/{}.xml"
EPG = ["https://epg.kanya.io/us/guide.xml.gz", PL.format("us") + ".gz", PL.format("br") + ".gz"]
STITCH = ("http://service-stitcher.clusters.pluto.tv/stitch/hls/channel/{id}/master.m3u8?terminate=false"
          "&deviceType=web&deviceMake=web&deviceModel=web&sid=1&deviceId={id}&deviceVersion=DNT&appVersion=DNT"
          "&deviceDNT=0&userId=&advertisingId=&app_name=&appName=web&marketingRegion={r}&serverSideAds=false")

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=120) as r:
        return r.read().decode("utf-8", "replace")

def famelack(c):
    try:
        return {x["name"]: x for x in json.loads(get(FL.format(c))) if x["sources"].get("streams")}
    except Exception as e:
        print("famelack falhou", c, e); return {}

def iptvorg(c):
    out, name = {}, None
    for line in get(IO.format(c)).splitlines():
        if line.startswith("#EXTINF"):
            name = re.sub(r"\s*\((\d+[pi])\)|\s*\[[^\]]+\]", "", line.rsplit(",", 1)[1]).strip()
            geo = "Geo-blocked" in line
        elif line and not line.startswith("#") and name:
            out.setdefault(name, {"name": name, "sources": {"streams": [line]}, "isGeoBlocked": geo}); name = None
    return out

def pluto(r):
    txt = get(PL.format(r))
    return {html.unescape(m.group(2)).strip(): (m.group(1), m.group(3) or "")
            for m in re.finditer(r'<channel id="([^"]+)">\s*<display-name>([^<]*)</display-name>\s*(?:<icon src="([^"]*)"/>)?', txt)}

def entry(group, label, url, logo=""):
    url = url.strip()
    if "youtube.com" in url or "youtu.be" in url:
        return None
    lg = f' tvg-logo="{logo}"' if logo else ""
    return f'#EXTINF:-1{lg} group-title="{group}",{label}\n{url}'

cfg = json.load(open("channels.json", encoding="utf-8"))
cache, out, report = {}, [], []
for group, c, names in cfg["famelack"]:
    if c not in cache:
        cache[c] = famelack(c)
        if c in cfg["iptvorg_fallback"]:
            for k, v in iptvorg(c).items():
                cache[c].setdefault(k, v)
    for item in names:
        src, _, label = item.partition("=")
        label = label or src
        x = cache[c].get(src)
        if not x:
            report.append(f"ausente: {group} / {src}"); continue
        geo = x.get("isGeoBlocked")
        if geo and group.split(" | ")[0] in cfg["skip_geoblocked_groups"]:
            report.append(f"geo ignorado: {group} / {src}"); continue
        e = entry(group, label + (" [geo]" if geo and c != "us" else ""), x["sources"]["streams"][0])
        if e: out.append(e)

pcache = {}
for group, r, names in cfg["pluto"]:
    if r not in pcache:
        try: pcache[r] = pluto(r)
        except Exception as ex: print("pluto falhou", r, ex); pcache[r] = {}
    for n in names:
        if n not in pcache[r]:
            report.append(f"ausente: {group} / {n}"); continue
        cid, logo = pcache[r][n]
        out.append(entry(group, n.replace("Pluto TV ", ""), STITCH.format(id=cid, r=r.upper()), logo))

def alive(url):
    try:
        req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status == 200
    except Exception:
        return False

for group, items in cfg.get("vod", {}).items():
    for title, path in items:
        url = "https://archive.org/download/" + urllib.parse.quote(path)
        if alive(url):
            out.append(f'#EXTINF:-1 group-title="{group}",{title}\n{url}')
        else:
            report.append(f"vod fora do ar: {title}")

stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
with open("playlist.m3u", "w", encoding="utf-8") as f:
    f.write(f'#EXTM3U x-tvg-url="{",".join(EPG)}"\n# atualizado {stamp} | fontes: famelack.com (MIT), iptv-org, Pluto TV, Internet Archive (dominio publico)\n')
    f.write("\n".join(out) + "\n")
with open("relatorio.txt", "w", encoding="utf-8") as f:
    f.write(f"{stamp} | canais: {len(out)}\n" + "\n".join(report) + "\n")
print(len(out), "canais;", len(report), "avisos")
