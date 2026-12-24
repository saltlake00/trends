"""data/2027.json과 template.html로 index.html을 만든다.

    python -X utf8 build.py

카드 그림이 없거나 공통 주제가 가리키는 항목이 없으면 종료 코드 1로 끝난다.
"""
import html, io, json, pathlib, sys

ROOT = pathlib.Path(__file__).parent
e = html.escape


def main():
    d = json.loads((ROOT / "data/2027.json").read_text(encoding="utf-8"))
    bad, ids, names = [], {}, {}
    tiles, groups, filters = [], [], ['<button type="button" data-g="" aria-pressed="true">전체</button>']
    for gi, g in enumerate(d["groups"], 1):
        filters.append(f'<button type="button" data-g="{gi}" aria-pressed="false">{e(g["name"])}</button>')
        out = [f'<section class="group" data-g="{gi}"><h2>{e(g["name"])}</h2>']
        for t in g["items"]:
            i = t["id"]
            ids[(i, "")], names[i] = i, t["name"]
            tl, c = t["tile"], t.get("cards")
            if c:
                cover = f'<img src="{c["dir"]}/01.png" alt="">'
            else:
                words = tl.get("words") or [a for a, _ in t["list"][:3]]
                cover = "".join(f"<b>{e(w)}</b>" for w in words)
            tiles.append(f'<li><a href="#{i}" data-g="{gi}"><span class="cover{" dark" if tl["dark"] else ""}" style="background:{tl["bg"]}">{cover}</span>{e(t["name"])}</a></li>')
            sw = f'<span class="sw" style="background:{t["swatch"]}"></span>' if t.get("swatch") else ""
            o = [f'<article class="item" id="{i}" data-head="{e(t["name"] + " " + t["sum"])}"><h3>{sw}{e(t["name"])}</h3>',
                 f'<div class="meta">{e(t["when"])}</div><p>{e(t["sum"])}</p>']
            if c:
                im = []
                for n in range(1, c["count"] + 1):
                    p = f'{c["dir"]}/{n:02d}.png'
                    if not (ROOT / p).is_file():
                        bad.append("그림 없음: " + p)
                    im.append(f'<img src="{p}" width="270" height="360" loading="lazy" tabindex="0" alt="{e(c["alt"])} {n}/{c["count"]}">')
                o.append('<div class="cards"><div class="track">' + "".join(im) + '</div><div class="nav"><button type="button" data-d="-1">이전 카드</button><button type="button" data-d="1">다음 카드</button></div></div>')
            if t.get("list"):
                li = []
                for n, (a, b) in enumerate(t["list"], 1):
                    ids[(i, a)] = f"{i}-{n}"
                    li.append(f'<li id="{i}-{n}"><b>{e(a)}</b> {e(b)}</li>')
                o.append('<ul class="keys">' + "".join(li) + "</ul>")
            if t.get("note"):
                o.append(f'<p class="meta">{e(t["note"])}</p>')
            if t.get("post", {}).get("public"):
                o.append(f'<p><a class="go" href="{e(t["post"]["url"])}" target="_top">블로그 글 읽기<svg width="8" height="14" viewBox="0 0 8 14" aria-hidden="true"><path d="M1 1l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></a></p>')
            o.append('<p class="meta">출처: ' + ", ".join(f'<a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a>' for n, u in t["src"]) + "</p></article>")
            out.append("".join(o))
        groups.append("\n".join(out) + "</section>")
    common = []
    for c in d["common"]:
        links = []
        for i, k in c["refs"]:
            if (i, k) not in ids:
                bad.append(f"공통 주제의 대상 없음: {i} {k}")
                continue
            links.append(f'<a href="#{ids[(i, k)]}">{e(k or names[i])}</a>')
        common.append(f'<li><strong>{e(c["name"])}</strong><div>{e(c["text"])}<br>{"".join(links)}</div></li>')
    n = len(names)
    page = (ROOT / "template.html").read_text(encoding="utf-8")
    for k, v in {"TITLE": e(d["title"]), "DESC": f"여러 기관이 발표한 2027년 트렌드 예측 {n}가지를 분야별로 모았습니다.",
                 "FILTERS": "".join(filters), "COMMON": "".join(common), "TILES": "".join(tiles), 
                 "GROUPS": "\n".join(groups), "CHECKED": e(d["checked"])}.items():
        page = page.replace("{{" + k + "}}", v)
    if "{{" in page:
        bad.append("채우지 않은 자리가 남음")
    io.open(ROOT / "index.html", "w", encoding="utf-8", newline="\n").write(page)
    print(f"예측 {n}개, 세부 항목 {len(ids) - n}개", *(bad or ["문제 없음"]), sep="\n")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
