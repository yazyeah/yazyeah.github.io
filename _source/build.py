"""Generate the public, English-only pages. Run with Python 3.10+, no packages."""
from pathlib import Path
from html import escape
from hashlib import sha256
import csv
import json
import math
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = "assets/yuang/"
ORIGIN = "https://yazyeah.github.io/"
NAME = "Yuang Zhou"
EMAIL = "yuangzhou83@gmail.com"
GITHUB = "https://github.com/yazyeah"
ORCID = "https://orcid.org/0009-0005-8378-9784"
SLAI = "https://www.slai.edu.cn/en"
HUST = "https://english.hust.edu.cn/"
STUDIO = "https://inkchime.amplify.app/"
AWS = "https://builder.aws.com/build/hackathons/f6996585-e410-3e91-911c-cffaf779e7ae/amplify-your-ideas"
EARLIER = "https://doi.org/10.2139/ssrn.6954445"
STUDIES = json.loads((HERE / "studies.json").read_text(encoding="utf-8"))
BENCHMARKS = json.loads((HERE / "mhfl.json").read_text(encoding="utf-8"))
ICONS = json.loads((HERE / "icons.json").read_text(encoding="utf-8"))
DESCRIPTION = "Yuang Zhou is a PhD student at SLAI and HUST studying how small language models help teams of robots coordinate tasks and make decisions under time constraints."


def save(path, text):
    dest = ROOT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def link(url, label, hint=""):
    title = f' title="{escape(hint)}"' if hint else ""
    return f'<a href="{escape(url)}"{title}>{escape(label)}</a>'


def contact(label, address):
    url = "mailto:" + address if label == "Email" else address
    icon = ICONS[label.lower()]
    return f'''<a href="{escape(url)}" aria-label="{label} {escape(address)}">
        <svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path fill-rule="evenodd" d="{icon}"/></svg>
        <span>{escape(address)}</span>
      </a>'''


def bibtex(s):
    names = ["{}, {}".format(n.split()[-1], " ".join(n.split()[:-1])) for n in s["authors"]]
    title = re.sub(r"\b(SC-FAST-LIVO2|UAQM-MedFuse|SLAM|BP)\b",r"{\1}",s["title"])
    fields = [("title",title), ("author", " and ".join(names)), *s["bibfields"], ("year",str(s["year"]))]
    if s.get("status"):
        fields.append(("note", f'Manuscript submitted to {s["venue"]}, {s["status"]}'))
    if s["doi"]:
        fields.append(("doi",s["doi"]))
    body = ",\n".join("  "+key+" = {"+value+"}" for key,value in fields)
    return "@" + s["bibtype"] + "{" + s["bibkey"] + ",\n" + body + "\n}"


def slug(s):
    return "research/" + s["slug"] + ".html"


def scholarly_meta(s):
    if not s or not s["doi"]:
        return ""
    fields = [("title",s["title"]), *(("author",n) for n in s["authors"]), ("doi",s["doi"]),
              ("publication_date",str(s["year"]))]
    if s["bibtype"] == "article":
        fields += [("journal_title",s["venue"]),("volume","77"),("firstpage","105277")]
    else:
        fields += [("conference_title",s["bibfields"][0][1]),("firstpage","157"),("lastpage","164")]
    return "\n".join(f'<meta name="citation_{k}" content="{escape(v)}">' for k,v in fields)


def metadata(s):
    if not s:
        return {
            "@context":"https://schema.org", "@type":"Person", "name":NAME,
            "url":ORIGIN, "sameAs":[ORCID,GITHUB], "jobTitle":"PhD student",
            "affiliation":[{"@type":"EducationalOrganization","name":"Shenzhen Loop Area Institute","url":SLAI},
                           {"@type":"CollegeOrUniversity","name":"Huazhong University of Science and Technology","url":HUST}],
            "knowsAbout":["Small language models","Post-training","Fine-tuning","Multi-robot coordination","Decision-making"],
        }
    record = {
        "@context":"https://schema.org", "@type":"ScholarlyArticle",
        "headline":s["title"], "url":ORIGIN+slug(s),
        "author":[{"@type":"Person","name":n} for n in s["authors"]],
        "isBasedOn":s["repo"],
    }
    if s["doi"]:
        record.update({"sameAs":"https://doi.org/"+s["doi"],"identifier":s["doi"],"datePublished":str(s["year"])})
    elif s.get("status"):
        record["creativeWorkStatus"] = s["status"]
    return record


def frame(main, s=None):
    title = s["title"] + " | " + NAME if s else NAME
    description = s["methods"][0] if s else DESCRIPTION
    url = ORIGIN + (slug(s) if s else "")
    directory = ("../" if s else "") + ASSETS
    def asset(name):
        source = (ROOT/ASSETS/name).read_bytes().replace(b"\r\n", b"\n")
        stamp = sha256(source).hexdigest()[:10]
        return directory+name+"?v="+stamp
    brand = '<a href="../index.html#research" class="home-link"><span aria-hidden="true">←</span> Yuang Zhou</a>' if s else '<h1>Yuang Zhou</h1>'
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<meta name="author" content="{NAME}">
<meta name="theme-color" content="#ffffff">
<meta name="color-scheme" content="light dark">
<link rel="canonical" href="{url}">
<link rel="icon" href="data:,">
<meta property="og:type" content="{'article' if s else 'website'}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{ORIGIN}{ASSETS}earth.webp">
{scholarly_meta(s)}
<script src="{asset("tone.js")}"></script>
<link rel="stylesheet" href="{asset("site.css")}">
<script defer src="{asset("site.js")}"></script>
<script type="application/ld+json">{json.dumps(metadata(s),ensure_ascii=False,separators=(',',':'))}</script>
</head>
<body class="{'article' if s else 'index'}">
<main>
  <header>
    {brand}
    <div class="tone" role="group" aria-label="Page brightness">
      <button type="button" data-level="0" aria-label="Dark" title="Dark">
        <svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M20.8 14.7A9.5 9.5 0 0 1 9.3 3.2a9.2 9.2 0 1 0 11.5 11.5Z"/></svg>
      </button>
      <input id="brightness" type="range" aria-label="Adjust brightness" min="0" max="100" step="1" value="100">
      <button type="button" data-level="100" aria-label="Light" title="Light">
        <svg width="17" height="17" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><path d="M12 1v3m0 16v3M1 12h3m16 0h3M4.2 4.2l2.2 2.2m11.2 11.2 2.2 2.2m0-15.6-2.2 2.2M6.4 17.6l-2.2 2.2"/></svg>
      </button>
    </div>
  </header>
{main}
</main>
<div class="margin-drawing" aria-hidden="true"></div>
</body>
</html>'''


def venue_line(s, detail=False):
    venue = f'<cite>{escape(s["venue"])}</cite>'
    if s.get("status"):
        return f'Submitted to {venue} <span class="review">({s["year"]}, {escape(s["status"])})</span>'
    if detail and s["detail"]:
        venue += ", " + s["detail"]
    return f'{venue} ({s["year"]})'


def repository_links(s):
    wiki = s["repo"].replace("https://github.com/", "https://deepwiki.com/", 1)
    return link(s["repo"],"Code") + " " + link(wiki,"DeepWiki")


def resources(s):
    if s["doi"]:
        return link("https://doi.org/"+s["doi"],"Paper") + " " + repository_links(s)
    return repository_links(s) + " " + link(EARLIER,"Earlier version","SAQM-MedFuse on SSRN")


def homepage():
    items = []
    for s in STUDIES:
        title = escape(s["title"]).replace("Long-Term SLAM", '<span class="term">Long-Term SLAM</span>')
        items.append(f'''      <li id="paper-{s["slug"]}">
        <a href="{slug(s)}">{title}</a>
        <div class="meta">
          <div class="venue">{venue_line(s)}</div>
          <div class="links">{resources(s)}</div>
        </div>
      </li>''')
    return frame(f'''  <div id="about">
    <p>I’m a PhD student at {link(SLAI,"SLAI","Shenzhen Loop Area Institute")} and {link(HUST,"HUST","Huazhong University of Science and Technology")}.</p>
    <p>I study how small language models can help teams of robots decide who does what and when. I explore how to train these models to weigh the benefits of a better plan against the cost of waiting.</p>
  </div>
  <section id="research">
    <span id="papers"></span><span id="portfolio"></span>
    <h2>Selected research</h2>
    <ul class="studies">
{chr(10).join(items)}
    </ul>
  </section>
  <section id="projects">
    <span id="open-source"></span>
    <h2>Projects</h2>
    <ul>
      <li id="inkchime">
        I built {link(STUDIO,"Inkchime")} for the {link(AWS,"AWS Amplify Your Ideas hackathon")}. You can draw a melody on a postcard and send it to a friend, who can add a second part to make a duet.
        <div class="meta links">
          {link(STUDIO,STUDIO.rstrip("/"))}
          <span class="links">
            {link(GITHUB+"/inkchime","Code")}
            <span class="sample" hidden><button type="button" id="listen" class="text-button" aria-pressed="false"><span>Listen to</span> <i>Trailhead</i></button></span>
          </span>
        </div>
        <audio id="music" preload="none" src="{ASSETS}trailhead.mp3"></audio>
      </li>
    </ul>
  </section>
  <section id="contact">
    <h2>Contact</h2>
    <address>
      {contact("Email",EMAIL)}
      {contact("GitHub",GITHUB)}
      {contact("ORCID",ORCID)}
    </address>
  </section>''')


def accuracy(s):
    options = ["UO", "KAIST 2 Nm", "KAIST 4 Nm"]
    buttons = "".join(f'<button type="button" class="text-button" aria-pressed="{str(i==0).lower()}" data-set="{i}">{n}</button>' for i,n in enumerate(options))
    rows = []
    static = []
    for name, *values in reversed(BENCHMARKS):
        text = [f"{mean:.2f} ± {sd:.2f}" for mean,sd in values]
        static.append(f'<tr><th scope="row">{name}</th>'+''.join(f'<td>{v}</td>' for v in text)+'</tr>')
        rows.append(f'''      <div class="measure" data-values="{escape(json.dumps(values))}">
        <span>{name}</span><div class="bar"><i style="width:{values[0][0]}%"></i></div><span class="score">{text[0]}</span>
      </div>''')
    return f'''  <section id="benchmark">
    <h2>Five training examples per class</h2>
    <p>On the University of Ottawa data, MHFL-MCA identified the correct bearing condition in 92.79% of the test examples. The KAIST tests measure how well each method works after a change in load.</p>
    <figure>
      <figcaption>Classification accuracy (%)</figcaption>
      <div class="enhanced">
        <div role="group" class="tabs" aria-label="Test set">{buttons}</div>
        <div class="measures" aria-live="polite" aria-atomic="true">{''.join(rows)}</div>
      </div>
      <div class="fallback"><table><thead><tr><th>Method</th>{''.join('<th>'+v+'</th>' for v in options)}</tr></thead><tbody>{''.join(static)}</tbody></table></div>
      <p class="note">Mean ± standard deviation for the eight remaining runs after excluding the highest and lowest of ten. The KAIST models trained at 0 Nm and were tested at 2 or 4 Nm with baseline noise at 0 dB. {link(s["repo"]+"/blob/main/README_en.md#results","Source data for Tables 5, 10 and 11")}.</p>
    </figure>
  </section>'''


def trajectory(correction):
    pts = []
    for i in range(151):
        u = i/150
        a = math.tau*u
        x = 308 - 202*math.cos(a) + 18*math.sin(3*a) + 22*math.sin(2*a) + 16*math.cos(4*a)
        y = 138 - 89*math.sin(a) - 26*math.sin(2*a) - 9*math.cos(3*a)
        x -= 67*u*(1-correction)
        y += 82*u*(1-correction)
        pts.append(f"{x:.1f},{y:.1f}")
    return " ".join(pts)


def loop_closure(s):
    return f'''  <section id="loop">
    <h2>Closing the loop</h2>
    <p>The robot returns to its starting point, but its estimated route ends a street away. A constraint between the start and end of the route helps correct the path in between.</p>
    <figure>
      <svg class="map" viewBox="0 0 580 344" role="img" aria-label="The estimated route ends away from its start. Applying the full correction closes the loop.">
        <defs><pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="currentColor" stroke-opacity=".1" stroke-width="1.25"/></pattern></defs>
        <rect width="580" height="344" fill="url(#grid)"/>
        <polyline class="raw" points="{trajectory(0)}"/>
        <polyline class="corrected" points="{trajectory(1)}"/>
        <circle class="start" cx="122" cy="129" r="9"/>
        <circle class="end" cx="122" cy="129" r="4"/>
      </svg>
      <figcaption class="legend"><span>Original estimate</span><span>With loop closure</span></figcaption>
      <div class="loop-control enhanced"><label for="correction">Correction</label><input id="correction" type="range" value="100" min="0" max="100"><output for="correction">100%</output></div>
      <p class="note">This diagram uses a synthetic route to illustrate drift correction. The project repository includes the {link(s['repo']+"/blob/main/assets/SLAM_Compare.png","actual mapping comparison")}.</p>
    </figure>
  </section>'''


def sensor_loss(s):
    with (HERE/"uaqm-stress.csv").open(encoding="utf-8") as f:
        cells = list(csv.reader(f))[1:]
    assert len(cells) == 25
    choices = {}
    cols = [f"{j/10:.1f}" for j in range(5)]
    rows = []
    for drop, noise, sbp, dbp, mean in cells:
        choices[int(float(drop)*100), f"{float(noise):.1f}"] = [float(i) for i in (sbp,dbp,mean)]
    for drop in range(0,101,25):
        out = ""
        for n in cols:
            sbp,dbp,mean = choices[drop,n]
            alpha = .035+.22*(mean-7.35)/2.15
            label = f"{drop}% PPG loss, noise {n}, mean error {mean:.2f} mmHg"
            out+=f'''<td><button type="button" class="cell" style="--heat:{alpha:.3f}" aria-label="{label}" data-mean="{mean:.2f}" data-sbp="{sbp:.2f}" data-dbp="{dbp:.2f}" aria-pressed="{str(drop==0 and n=='0.0').lower()}" disabled>{mean:.2f}</button></td>'''
        rows.append(f'<tr><th scope="row">{drop}%</th>{out}</tr>')
    return f'''  <section id="stress">
    <h2>When the pulse signal drops out</h2>
    <p>With ten calibration examples per person and no added noise, the mean absolute error rose from 7.35 to 8.70 mmHg when the PPG signal disappeared.</p>
    <figure>
      <figcaption>Mean absolute error (mmHg)</figcaption>
      <p class="note">Rows show PPG loss. Columns show Gaussian noise σ. <span class="enhanced">Choose a cell for the systolic and diastolic errors.</span></p>
      <table class="grid" aria-label="Mean absolute error by PPG loss and noise level"><thead><tr><th scope="col">Loss</th>{''.join('<th scope="col">'+n+'</th>' for n in cols)}</tr></thead>
        <tbody>{''.join(rows)}</tbody>
      </table>
      <output class="readings enhanced" aria-live="polite" aria-atomic="true">
        <span>Systolic <b id="sbp">9.44</b></span><span>Diastolic <b id="dbp">5.26</b></span><span>Mean <b id="mean">7.35</b></span>
      </output>
      <p class="note">The {link(s["repo"]+"/blob/main/results/diagnostics/joint_dropout_noise_grid_2d.csv","reported results")} cover 4,560 query segments in the MIMIC-BP test set. This research model has no clinical validation and should not guide medical decisions.</p>
    </figure>
  </section>'''


def article(s):
    figs = {"mhfl-mca":accuracy, "sc-fast-livo2":loop_closure, "uaqm-medfuse":sensor_loss}
    authors = ", ".join(s["authors"][:-1]) + ", and " + s["authors"][-1]
    venue = venue_line(s, detail=True)
    note = ""
    if not s["doi"]:
        note = f'''    <p class="note">The {link(EARLIER,"earlier SSRN preprint")} uses the name SAQM-MedFuse. This page follows the {link(s["repo_record"],"revised UAQM-MedFuse record")}.</p>'''
    ref = link("https://doi.org/"+s["doi"],s["doi"]) if s["doi"] else link(s["repo_record"],"Citation record")
    links = []
    for label,dest in s["resources"]:
        url = s["repo"]+dest if dest.startswith("/") else dest
        links.append(f'      <li>{link(url,label)}</li>')
    return frame(f'''  <article>
    <h1>{escape(s["title"])}</h1>
    <p class="authors">{escape(authors)}</p>
    <p class="meta venue">{venue}</p>
    <p class="meta links">{repository_links(s)} {ref}</p>
{note}
    <section>
      <h2>Method</h2>
      <p>{s["methods"][0]}</p>
      <p>{s["methods"][1]}</p>
    </section>
{figs[s["slug"]](s)}
    <section id="resources">
      <h2>Resources</h2>
      <ul>
{chr(10).join(links)}
      </ul>
    </section>
    <section id="citation">
      <h2>Citation</h2>
      <details>
        <summary>BibTeX</summary>
        <pre tabindex="0">{escape(bibtex(s))}</pre>
        <button type="button" id="copy" class="text-button enhanced" aria-live="polite">Copy BibTeX</button>
      </details>
      <p><a href="../{ASSETS+s['slug']}.bib" download>Download citation</a></p>
    </section>
  </article>
  <footer>{link("../index.html#research","All research")}</footer>''',s)


def build():
    save("index.html",homepage())
    for paper in STUDIES:
        save(slug(paper),article(paper))
        save(ASSETS+paper["slug"]+".bib",bibtex(paper))
    urls = ["",*(slug(s) for s in STUDIES)]
    xml = ['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml.extend("  <url><loc>"+ORIGIN+path+"</loc></url>" for path in urls)
    save("sitemap.xml","\n".join(xml+["</urlset>"]))
    print("Generated the homepage, three research pages, citations and sitemap.")


if __name__ == "__main__":
    build()
