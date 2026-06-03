# Five of the fifteen most expensive European tram projects are British - NationBuilder package

This package contains the self-contained NationBuilder embed files for the no-logo interactive chart, plus `full-source/` with the original package files.

How the iframe embed works:
- `chart-page-template.html` is pasted into one dedicated NationBuilder chart page.
- `embed-iframe-snippet.html` is pasted into the page or document template where the chart should appear.
- The iframe loads that dedicated chart page inside the destination page, keeping the chart isolated from NationBuilder theme CSS.

Files in this package:
- `chart-page-template.html`: paste this into the dedicated chart page `Template` tab.
- `embed-iframe-snippet.html`: paste this into the destination page `Template` tab after replacing `CHART_PAGE_URL`.
- `standalone-preview.html`: local preview copy of the chart page.
- `full-source/brand-assets/`: BRM brand assets, including fonts.
- `full-source/charts/png/`: chart PNG outputs and reference previews.
- `full-source/raw-data/`: chart CSV data.
- `full-source/python-scripts/`: render/build scripts used for the chart, where available.
- `full-source/html-templates/`: original interactive HTML files from the working folder, where available.
- `full-source/original-no-logo-package/`: exact files from the ordered no-logo package used to create this NationBuilder package.

Admin steps:
1. Create a new `Basic` page for this chart only. Suggested slug: `chart-09-expensive-european-tram-projects-chart`.
2. Open that page's `Template` tab. If NationBuilder asks, create a custom template first.
3. Turn on `Ignore layout template` so the chart page renders without the normal site header/footer.
4. Replace the template contents with `chart-page-template.html`, then save and publish.
5. Open the live chart page and copy its full URL.
6. Open the page or document template where the chart should appear and paste `embed-iframe-snippet.html`.
7. Replace `CHART_PAGE_URL` with the live chart page URL and save.
8. Preview the page. The suggested iframe height is `741px`; adjust it if the page layout needs more or less vertical space.

Uploads required:
- None for the recommended NationBuilder route.
- `full-source/` is only needed if someone wants to inspect, edit, or regenerate the chart outside NationBuilder.

Notes:
- Keep the dedicated chart page out of navigation if it only exists to be embedded.
- This is the no-logo version of the chart.
