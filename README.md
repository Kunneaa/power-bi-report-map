# Inside the retail report

[**Explore the five Power BI pages ↗**](https://kunneaa.github.io/power-bi-report-map/) · [Layout](docs/layout.json) · [Extractor](extract.py) · [Checks](test_extract.py)

I built a Power BI report for my FreshRetailNet-50K project. This viewer reads the original page dimensions and visual positions. It lets you inspect the report structure without sharing business values, raw records, report text, measures or research code.

[![Report structure extracted from the executive overview](preview.png)](https://kunneaa.github.io/power-bi-report-map/)

| Original page | Components | Design choice |
| --- | ---: | --- |
| [Executive overview](https://kunneaa.github.io/power-bi-report-map/#page-1) | 12 | Keep sales trends and availability in view together. |
| [Products and stores](https://kunneaa.github.io/power-bi-report-map/#page-2) | 10 | Separate full-period summaries from measures that respond to date filters. |
| [Demand forecast](https://kunneaa.github.io/power-bi-report-map/#page-3) | 15 | Keep the forecast origin, target date and evaluation group distinct. |
| [Stockout monitoring](https://kunneaa.github.io/power-bi-report-map/#page-4) | 11 | Expose weekday and hour together. Avoid drawing store-level conclusions from global patterns. |
| [Priorities](https://kunneaa.github.io/power-bi-report-map/#page-5) | 8 | Compare location, timing and product patterns before deciding what to investigate. |

## Verify the release

```sh
python3 -m unittest -v
python3 -m http.server 8080 --bind 127.0.0.1 --directory docs
```

Open [localhost](http://127.0.0.1:8080). Choose a page and select any component to see its dimensions and position. The color key and English annotations belong to this viewer. The original Power BI project stays private.

### Check browser behavior

The browser test serves the viewer on loopback, selects all 56 components at three screen widths and checks browser navigation. It verifies that choosing the active page preserves the selected component.

```sh
uv run --no-project -p3.12 --with playwright==1.66.1 playwright install --only-shell chromium
uv run --no-project -p3.12 --with playwright==1.66.1 python check_viewer.py
```

## Inspect another report locally

```sh
python3 extract.py /path/to/Report/definition/pages > layout-review.json
```

The script takes a local Power BI enhanced report definition (PBIR) folder. It outputs page dimensions and ordered rectangles using a fixed set of visual types. It stops on unsupported layouts. It does not export query text, report names, identifiers, data bindings or expressions. Check output before sharing because the arrangement itself can be confidential. The public regression test checks the dimensions and component counts of this specific report.
