# Maintaining Yuang Zhou’s homepage

The root homepage and the three research pages are plain HTML. GitHub Pages serves the checked-in files. There are no runtime packages, custom web fonts, external scripts or build steps on the server.

Run the generator from the repository root with Python 3.10 or newer.

```sh
python -B _source/build.py
python -m http.server 8000 --bind 127.0.0.1
```

Visit [the local preview](http://127.0.0.1:8000/). Commit the generated pages, citations and sitemap alongside source changes. Run the generator after changes to either JavaScript file or the stylesheet so that their cache keys stay current.

## Editing content

- The identity, contact links and project live in `build.py`. The full biography appears at all screen sizes. The GitHub and ORCID paths in `icons.json` come from [Simple Icons](https://github.com/simple-icons/simple-icons) ([CC0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md)). The envelope is an original outline.
- `studies.json` holds the papers in display order, including author order, titles, publication information and external links. Keep article slugs stable so existing links keep working.
- The first paper follows the [publisher’s volume year](https://doi.org/10.1016/j.aei.2026.105277). The [IEEE article](https://doi.org/10.1109/AIRC69745.2026.11631407) links to the main code repository and a separate Catkin workspace.
- The [UAQM-MedFuse citation file](https://github.com/yazyeah/UAQM-MedFuse/blob/main/CITATION.cff) supplies the title and authors. The current submission status is recorded separately in `studies.json`. Keep the BibTeX type as `unpublished` during review. The [SSRN DOI](https://doi.org/10.2139/ssrn.6954445) belongs to the earlier SAQM-MedFuse manuscript.
- Each article has its own figure function in `build.py`. The three research entries pair the GitHub repository with its matching DeepWiki page. Inkchime has a separate set of links.

## Figure and media sources

- `mhfl.json` stores mean and standard deviation pairs for the five-example setting in [Tables 5, 10 and 11](https://github.com/yazyeah/MHFL-MCA-Codes-Datasets-and-Results/blob/main/README_en.md#results), in the order UO, KAIST at 2 Nm and KAIST at 4 Nm.
- The loop correction figure is a schematic with a synthetic path. Its caption links to the authors’ [mapping comparison](https://github.com/jxk6575/SC_FAST_LIVO2/blob/main/assets/SLAM_Compare.png).
- `uaqm-stress.csv` contains five aggregate columns from the [published dropout and noise grid](https://github.com/yazyeah/UAQM-MedFuse/blob/main/results/diagnostics/joint_dropout_noise_grid_2d.csv).
- `assets/yuang/earth.webp` is an original, AI-generated pencil drawing. The stylesheet reverses the same lines on dark backgrounds and keeps the drawing outside the reading column.
- `assets/yuang/trailhead.mp3` is a compressed preview of `inkchime/media/trailhead.wav`. The browser loads it only after a visitor requests playback. Both the project name and the visible website address point to the live Inkchime app.

## Checking a change

Check the homepage at phone and desktop widths, including both sides of the 544 px and 912 px breakpoints. Check a midrange brightness and both endpoints, follow the research links, and compare each displayed BibTeX entry with its download. The full biography, links, article text, tables and references remain readable with scripting disabled.
