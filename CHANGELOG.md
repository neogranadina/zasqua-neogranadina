# Changelog

All notable changes to Zasqua — the Neogranadina archive at [zasqua.org](https://zasqua.org) — are documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). This is the **instance** changelog (the deployed site); the publishing engine has its own changelog at [`@ucsb-ampl/zasqua`](https://github.com/UCSB-AMPLab/zasqua).

## [1.4.1] — 2027-01-01

Updated to the Zasqua engine 1.8.1, which corrects the filters, counts and waits in the search page and in the entities and places explorers. When Backblaze refuses to delete some files during a site deploy, the deploy now tries again before it fails.

### Changed

- **Updated to the Zasqua engine 1.8.1** (from 1.8.0), pinned in `package-lock.json`. See the [engine changelog](https://github.com/UCSB-AMPLab/zasqua/blob/main/CHANGELOG.md). The METS records at manifests.zasqua.org keep their dates as they are until they are generated again.

### Fixed

- **Entities explorer.** The filters "Primary function" and "Date" are applied to the graph as well as the list. A filter chosen after "Person" no longer takes over ten seconds. "Filter by explorer view" works together with the other filters, and "View all" opens the list of functions.
- **Filter counts on a page opened from a link.** When the link already had a search or a filter, the other filters could have a count of 0 or be missing.
- **Links to a decade.** The two halves of the 1700s have their own address, and the link to a decade whose first year has no records opens that decade.
- **Versions of Hugo and Pagefind in the colophon.** It gave 0.160 and 1.5.2; the site is built with 0.172 and 1.6.0.
- **Refused deletions are tried again.** When Backblaze refused a deletion because it was getting too many requests, `deploy/upload-to-b2.py` counted it as failed and moved on, so 4 refusals in 125,313 made a whole deploy fail. It now sends the failed deletions again, ten at a time, in up to three passes, unless more than 1,000 have failed.
- **The redirect table is uploaded once the whole site is.** The deploy workflow skipped it when old files could not be deleted or the 5% limit stopped the deletions, although every new page was live. The run still fails in those cases.
- **Copying one bucket to another respects `--no-delete`, and deletes nothing when a copy fails.** `deploy/upload-to-b2.py --copy-from` used to delete the files missing from the source in both cases.

## [1.4.0] — 2026-12-26

Updated to the Zasqua engine 1.8.0. Description pages now show every role a person has in a document, with the name as written, and descriptions can be found by the names of the people linked to them. The site is ready to show relations between people and links between descriptions once they are in the export Fisqua publishes.

### Added

- **The links between related descriptions are fetched.** `deploy/fetch-export-r2.py` copied only the files it names, so `description_links.json`, a file engine 1.8.0 can read, never reached the build. It is optional: a copy from an earlier run is removed when the export has none.
- **The staging site can be built from Fisqua's staging export.** The deploy workflow always read production's export, so data that only Fisqua staging has could not be tried on staging.zasqua.org. The new `export_bucket` input chooses the bucket, and the run stops if staging data would reach any other site or the authority records. A site built this way is marked with a file, and the upload scripts refuse to copy its bucket to production.

### Changed

- **Updated to the Zasqua engine 1.8.0** (from 1.7.1), with Hugo 0.172.2, pinned in `package.json`. See the [engine changelog](https://github.com/UCSB-AMPLab/zasqua/blob/main/CHANGELOG.md).
- **The language setting in `hugo.toml`** is now `locale`, the name Hugo has used since 0.158, instead of `languageCode`.
- **A deploy to Backblaze B2 uploads the HTML last.** `deploy/upload-to-b2.py`, which production uses, uploaded pages and the files they link in no set order, so during a deploy a browser could read a new page, receive an old script and keep it for seven days. The HTML is now uploaded once every other file is in place. If any other file fails, no HTML is uploaded; if any upload fails, nothing is deleted.
- **The Worker requests scripts from the origin with their version.** Engine 1.8.0 adds a content version to script addresses (`/js/place.js?v=…`), which the Worker left out of its request to the origin, so Cloudflare could answer a new address with a copy of the old script.

### Fixed

- **The cache is purged after an upload that partly failed.** The deploy workflow purged Cloudflare's cache only when every step before had succeeded, so after a partial upload, or when only the redirect table failed, old copies were served beside the new files until they expired. It now purges whenever a file was uploaded or deleted, and the run still fails.

## [1.3.2] — 2026-12-22

Updated to the Zasqua engine 1.7.1, which fixes the place pages on which no descriptions were listed.

### Fixed

- **Descriptions on place pages.** Since 1.3.0, no description was listed on the page of a place linked to any description dated to a day or a month, such as the page of Soata: only "Cargando..." was shown. The descriptions are listed again.

### Changed

- **Updated to the Zasqua engine 1.7.1** (from 1.7.0). See the [engine changelog](https://github.com/UCSB-AMPLab/zasqua/blob/main/CHANGELOG.md).

## [1.3.1] — 2026-12-17

Updated to the Zasqua engine 1.7.0. The external identifiers on entity and place pages come from the resources named in the export Fisqua publishes.

### Changed

- **Updated to the Zasqua engine 1.7.0** (from 1.6.0), with Hugo 0.169.0 and Tailwind CSS 4.3.5, pinned in `package.json`. See the [engine changelog](https://github.com/UCSB-AMPLab/zasqua/blob/main/CHANGELOG.md).
- **External identifiers come from the export's list of resources.** Entity and place pages show the identifiers for the resources named in the `authority_sources` of the `vocabulary.json` Fisqua publishes. DBE identifiers are linked again, to the biographies of the Real Academia de la Historia at historia-hispanica.rah.es. VIAF, TGN and WHG identifiers are linked as before, and HGIS identifiers are still shown without a link.
- **The record-count test compares the built files with the export they were built from,** instead of with the counts of the April 2026 export.
- **Tests run in at most two worker processes.**

## [1.3.0] — 2026-11-09

The cutover to Fisqua. The site is built from the export that Fisqua publishes, on the Zasqua engine 1.6.0. Repository pages, the home cards and the colophon's citation, license and contact come from the records Fisqua publishes, and the addresses retired with the new codes redirect to the current ones.

### Changed

- **The site is built from Fisqua's export.** The deploy fetches the export that Fisqua publishes to the R2 bucket `zasqua-export`, under `neogranadina/`, instead of the export of the retired cataloguing backend kept in Backblaze B2 since April 2026. The `export_source=b2` input still builds from that older export.
- **Updated to the Zasqua engine 1.6.0** (from 1.4.1), pinned in `package.json`. See the [engine changelog](https://github.com/UCSB-AMPLab/zasqua/blob/main/CHANGELOG.md).
- **Repository pages come from the repository record.** Each repository's page takes its title, subtitle, image, place, contact details and the description of the institution from the records Fisqua publishes, instead of text written into the site's templates.
- **Home page cards come from the repository records.** The five cards take their titles, subtitles, images and order from the records Fisqua publishes. The Narra la Independencia card still opens its collection, now set in `hugo.toml` instead of the site's templates.
- **Settings for engine 1.6.0.** The site names its web fonts in `font_stylesheets` and the places explorer's opening view in `place_explorer_bounds` (the box around Colombia shown when the explorer is opened, as before). The theme sets the engine's role-named colour tokens (primary, secondary, tertiary, accent) in place of the palette names, which engine 1.6.0 deprecates; the colours are unchanged. The header, footer, homepage and repository page read their interface strings from the engine's language files instead of `ui.yaml`. Requires engine 1.6.0.
- **The colophon's citation comes from the publisher record.** Engine 1.6.0 draws the «Cómo citar» section from the citation template Fisqua publishes, in place of the section written in the colophon page; each description page shows its own citation. Requires engine 1.6.0.
- **The colophon's license and contact come from the publisher record.** Engine 1.6.0 draws «Licencia» from the federation's terms of use and «Contacto» from its email, after «Cómo citar», in place of the two sections written in the colophon page. The sentence on the AGPL-3.0 license of the site's code, and the link for reporting errors in the site, move to the end of «Versión y código». Requires engine 1.6.0 and an export whose publisher record carries the terms of use.
- **Short notes in `hugo.toml`.** Each setting carries a short note in English and Spanish on what it does here; the full explanations are in the starter template's `hugo.toml`.
- **The archive's marks.** The Neogranadina pomegranate is shown in the header in burgundy and on the home photograph in white, and the Neogranadina seal opens the colophon in black and the footer in white. The footer is set through `footer_logo`, `footer_seals` (the AMPL logo) and `footer_tagline` in `hugo.toml` instead of a footer template of the site's own, and the copyright line is built by the engine from the publisher's legal name. Requires engine 1.6.0.
- **The Zasqua mark for the engine.** The Zasqua pomegranate, drawn in ink, marks the engine. It is the favicon, now the fruit alone instead of the whole lockup, and engine 1.6.0 shows it beside its credit in the footer and in a section on the engine at the end of the colophon, which replaces the colophon's own paragraph on the engine.

### Added

- **Retired addresses redirect to the current ones.** The exports now record the former codes of recoded entities, places and descriptions. The deploy workflow turns them into a redirect table in Cloudflare KV, and the Worker answers an old `/<code>/` address with a permanent (301) redirect to the new one, but only when the site has no page at the old address. Exports without former codes produce an empty table and change nothing.
- **METS, EAC-CPF and Linked Places records.** The deploy can generate them and upload them, additively, to `manifests.zasqua.org`. The step runs only against production.
- **The IIIF Worker.** The code of the Worker that serves `iiif.zasqua.org` from Backblaze B2 is now in this repository.

## [1.2.1] — 2026-07-07

Maintenance release. Takes the Zasqua engine 1.4.1, sharpens static-asset caching, and moves the site's object storage to Backblaze B2. The site's content, URLs, and interface are unchanged.

### Changed

- **Updated to the Zasqua engine 1.4.1** (from 1.4.0), pinned in `package.json`; the colophon now reports the engine as 1.4.1. This carries the engine's search refinement: very short free-text terms (under three characters) are no longer sent to Pagefind, so a short, common fragment no longer triggers a slow full-corpus ranking pass. Filter selections are unaffected. See the [engine changelog](https://github.com/UCSB-AMPLab/zasqua/blob/main/CHANGELOG.md).
- **Static assets carry correct cache lifetimes.** Pagefind's content-hashed index chunks are now served as immutable with a one-year lifetime, while its versioned runtime files use a shorter seven-day window — improving repeat-visit load times with no risk of stale search data.
- **Site served from Backblaze B2.** The deployed site's object storage moved from Cloudflare R2 to Backblaze B2. This is an infrastructure change only; content, URLs, and behaviour are unchanged.

## [1.2.0] — 2026-07-06

Engine uptake. The site moves from Zasqua engine 1.2.0 to 1.4.0. The Neogranadina overlay itself is unchanged — only the pinned engine version — so the changes below are the engine's, surfaced on this site. See the [engine changelog](https://github.com/UCSB-AMPLab/zasqua/blob/main/CHANGELOG.md) for the full engine history.

### Changed

- **Updated to the Zasqua engine 1.4.0** (from 1.2.0), pinned in `package.json`; the colophon now reports the engine as 1.4.0.
- **Date facet counts follow the archival century convention.** Century and decade tallies in the search and entity date filters now match the index: a boundary year such as 1700 falls under siglo XVII (not XVIII), and each century's total equals the sum of the decades and years beneath it — replacing the previous colloquial grouping.
- **IIIF viewer controls hardened.** The TIFY deep-zoom viewer's page controls and the "Miniaturas" thumbnail toggle are driven through the viewer's public interface, making them resilient to viewer load timing.
- **Network graph reads entity metadata from the authority index** rather than from rendered page markup, so an expanded entity's name, type, and document count render reliably.

### Fixed

- **Apostrophes in place names no longer break the place timeline.** A single quote in a place name is now escaped when the timeline markup is built.

## [1.1.0] — 2026-06-08

Standalone-engine migration. Zasqua's publishing software was extracted into a reusable, separately versioned engine ([`@ucsb-ampl/zasqua`](https://github.com/UCSB-AMPLab/zasqua)); this repository is now a thin instance overlay that consumes it. The site output is unchanged — the migration is architectural — but the software that builds it is no longer bundled here. (The pre-migration self-contained code is archived at [`neogranadina/zasqua`](https://github.com/neogranadina/zasqua).)

### Changed

- **Built on the standalone Zasqua engine.** The self-contained build (Hugo invocations, enrichment scripts, base layouts) is gone; the site is now produced by `zasqua build` from the published engine, pinned in `package.json`. This repository carries only the Neogranadina overlay — identity theme, content, configuration, and deploy machinery.
- **Colophon rewritten** to distinguish the archive from the engine: it now shows the instance version and the engine version separately, links each to its own repository, and credits [Fisqua](https://github.com/UCSB-AMPLab/fisqua) as the cataloguing source, replacing the reference to the retired Django backend.
- **Footer simplified.** The duplicated institutional paragraph was removed, and the "Código fuente" source-code link is now carried by the engine's attribution line — pointing at the engine repository — rather than hardcoded in the instance.

### Removed

- The self-contained build pipeline (`build.sh`, the in-repo `scripts/`, `layouts/`, and enrichment steps) — now provided by the engine.

## [1.0.2] — 2026-05-02

Licensing and rename pass. The repo is now `zasqua` (was `zasqua-frontend`), and the site ships under AGPL-3.0 instead of GPL-3.0. The footer carries an explicit "Código fuente" link to the GitHub repo on every page, satisfying AGPL §13's network-service source-offer requirement directly rather than relying on the colofon link alone. Citation metadata and credits in `CITATION.cff`, `package.json`, and the README are updated to match.

### Changed

- **Repository renamed from `zasqua-frontend` to `zasqua`.** GitHub auto-redirects the old URL, so existing clones, issues, and PR references continue to resolve. The `package.json` `name` field, `CITATION.cff` metadata, README heading and intro, and all colofon GitHub links are updated to the new name.
- **Footer source-code link.** `layouts/_partials/footer.html` now carries a "Código fuente" link to the GitHub repo on every page, alongside the existing colofon link, satisfying AGPL §13's network-service source-offer requirement explicitly. File version footer bumped from `v1.0.0` to `v1.0.1`.
- **Relicensed from GPL-3.0 to AGPL-3.0.** Zasqua now ships under the [GNU Affero General Public License v3.0](LICENSE), bringing it in line with the rest of AMPL's open-source platforms. The practical effect is narrow but pointed: anyone running a modified Zasqua as a network service for third parties must publish their modifications under the same license. Self-hosting institutions have no additional obligation. This change was made by the sole copyright holder; no contributor consent process was required.
- **`package.json`** — `license` swapped from `GPL-3.0-only` to `AGPL-3.0-only`; `author` restructured to name Juan Cobo Betancourt, with AMPL and Neogranadina moved into a new `contributors` array.
- **Colofon licence section** at `/colofon/` (`layouts/colofon/list.html`) updated to advertise AGPL-3.0 and link to `gnu.org/licenses/agpl-3.0.html`, keeping the live site coherent with the new `LICENSE` file. The Colombian-Spanish tone of the section is preserved unchanged.

### Added

- **Citation file.** The repo now ships a `CITATION.cff` file with author and project metadata, enabling GitHub's "Cite this repository" button. Authors are Juan Cobo Betancourt, with AMPL and Neogranadina credited as institutional contributors.
- **Trademark notice.** README clarifies that AGPL covers the code, not the names "Zasqua", "Fisqua", or "AMPL".
- **Credits section in README** names Juan Cobo Betancourt as developer alongside the existing AMPL and Neogranadina institutional credits.

## [1.0.1] — 2026-04-22

Post-v1.0 hotfix pass. Fixes a class of 404s on non-ASCII URLs, brings search-engine indexability into proper shape, and cleans up a couple of build-pipeline loose ends.

### Fixed

- **Non-ASCII URL 404s.** The Cloudflare Worker was passing the percent-encoded `url.pathname` to R2 as a literal key, while R2 stores keys as raw UTF-8. Every URL containing a diacritic — e.g. `co-cihjml-acc-09474-eclesiástico-i-cap` — returned 404 on both zasqua.org and staging.zasqua.org. The Worker now decodes the pathname up front; all diacritic-containing slugs resolve correctly.

### Added

- **Sitemap index with shards.** A new post-build step (`scripts/shard-sitemap.py`) splits the sitemap into shards of at most 45,000 URLs and rewrites `sitemap.xml` as a sitemap index. The single 191,501-URL sitemap previously overshot Google's 50,000-URLs-per-file limit by roughly four-fold; crawlers were silently truncating the file and ingesting only the first 50K entries, leaving about three-quarters of the archive unindexed.
- **`<link rel="canonical">` on every page.** Injected in the base layout head. Resolves duplicate-content ambiguity for search engines on any URL-variant entry points.
- **Hugo-rendered `robots.txt` with `Sitemap:` directive.** Cloudflare's Managed Robots.txt feature prepends its AI-bot rules at the edge, so the served file ends up with both Cloudflare's bot controls and our `Sitemap:` pointer.

### Removed

- Stale `scan-links` smoke step from the staging deploy workflow. The `scripts/scan-links.js` it called had been removed during the v1.0 cleanup but the workflow step was left behind, causing every deploy to fail at that step regardless of whether the upload itself succeeded.
- Five build-output files previously tracked by mistake under `public/` (`public/js/entity-explorer.js`, `public/js/place-explorer.js`, and three Pagefind sidecar JSON files). The `static/` tree is the real source for the JS; Pagefind regenerates the sidecars every build.

## [1.0.0] — 2026-04-21

The v1.0 rebuild. Over the last six weeks Zasqua was re-engineered from the ground up: static generator swapped, search architecture rewritten, three explorer surfaces audited and tuned for corpus-scale browsing, and a proper staging → prod deploy pipeline introduced. Existing permalinks, external links, and search engines continue to resolve.

### Changed

- **Static site generator — Eleventy → Hugo Extended 0.160.** Every Nunjucks template ported to Go templates, all 18 Eleventy filters and shortcodes replaced or moved into the enrichment pre-compute layer, Tailwind v4 compiled through Hugo's resource pipeline with SRI integrity attributes and per-build cache-busting hashes.
- **Search — Pagefind upgraded to 1.5, split into three corpus-isolated indices.** Descriptions, entities, and places now each have their own Pagefind bundle, generated directly from the enriched JSON by a Node-API generator rather than by walking rendered HTML. Cross-facet counts now narrow correctly on all three surfaces; the pre-1.0 regression where filter counts froze on the unfiltered baseline is gone.
- **Cold-click performance — pivot and triple sidecars on every explorer.** Six gzipped sidecars (one pair and one triple per surface) ship alongside each Pagefind bundle and resolve first-click facet counts without waiting for Pagefind's WebAssembly to initialise. First-click deep-linked views now render in tens of milliseconds instead of ten-plus seconds.
- **`/buscar/` (document search).** Eleven pre-audit bugs resolved in one pass: country and "Imágenes disponibles" filters now work, a `reference_code` sort key was added, backend field-name mismatches were corrected, and raw English facet values were translated to Spanish labels.
- **`/entidades/` (entity explorer).** Year-range arrays per entity drive century/decade date facets. Sort toggle now matches the search page (most recent / alphabetical / reference code). Entity graph expandability rebuilt on per-entity `doc-entities/{code}.json` sidecars — a 900-document focal that used to take 20–45 seconds of serial Pagefind round-trips now renders in under a second.
- **`/lugares/` (place explorer).** Singleton places no longer leak into the explorer index, restoring the Eleventy-era invariant. MapTiler vector basemap replaces the previous tiles with hover tooltips showing place names and document counts. Viewport-scoped facet counts reflect only places currently visible on the map. Century and decade date-tree facets added.
- **Timelines and dates.** A three-bucket chronological sort on entity and place detail-page timelines puts ISO-dated entries in true chronological order, freeform-date entries in fallback string order, and undated entries at the tail. Upstream backend fixes normalised 7,271 hyphen-range dates (`1540-1549`) and 656 DD/MM/YYYY strings, which now render via `formatDateNarrative` instead of as raw literals.
- **Record provenance.** An ISAD(G) Control section was added to every description, entity, and place detail page, carrying the per-record last-maintenance date, responsible institution, and canonical identifiers. The site-wide build-date footer was removed in favour of per-record provenance dates — the previous footer changed on every build and defeated the CDN diff-upload.
- **Deploy pipeline.** A staging environment was introduced that hosts every build from `main` via `deploy-staging.yml`. Promote-to-prod is an explicit manual operation that copies the staging bucket to the production bucket bit-for-bit, requires a literal `PROMOTE` confirmation, and purges the production Cloudflare cache only on a fully successful copy. `scripts/upload-to-r2.py` gained an ETag-based diff pass (skips unchanged files), a 5% delete safety cap with explicit override, and bucket-to-bucket copy mode.

### Added

- Pre-production staging environment as a verifiable surface before any promote.
- ISAD(G) Control section on description, entity, and place detail pages.
- Sort toggle parity across `/buscar/`, `/entidades/`, and `/lugares/`.
- Century and decade date-tree facets on all three explorer surfaces.
- Hover tooltips on map markers in the place explorer and place detail pages.
- Per-entity `doc-entities/{code}.json` sidecars driving graph expandability.
- Pair-wise and triple-wise pivot sidecars driving cold first-click facet counts.
- Vitest and pytest test suites covering enrichment, Pagefind facets, and the R2 uploader.

### Fixed

- Graph expandability on large entities (800+ documents) that previously failed or took tens of seconds now renders in under a second.
- Chronological timeline sort on entity and place detail pages that was string-sorting freeform Spanish dates now uses three-bucket ISO-date sorting.
- 7,927 description pages that rendered malformed date strings (DD/MM/YYYY and hyphen-range) now render formatted dates.
- `/buscar/` cross-facet counts that stuck on the unfiltered baseline after the first filter click.
- Post-"Ver todos" sidebar collapse on `/buscar/` when repository was the single active facet.
- Active-single-value "(0)" badge regression on `/buscar/` and `/entidades/`.
- Singleton places leaking into the `/lugares/` explorer.
- Stale entity codes in `/entidades/` example buttons refreshed against the current authority export.
- Map world copies disabled on place explorer and detail maps — South American markers no longer duplicate over the Pacific.

### Removed

- Eleventy and all Nunjucks templates. The `src/` tree is gone.
- Pagefind HTML-scan indexing — replaced by the Node-API generator.
- Merged single-index Pagefind bundle — replaced by three corpus-isolated indices.
- Site-wide build-date footer — replaced by per-record provenance dates.
- Eleventy-era `deploy.yml` and `test-upload.yml` workflows — replaced by `deploy-staging.yml` and `promote-to-prod.yml`.

### Security

- Staging is excluded from search-engine indexing at both `/robots.txt` and `X-Robots-Tag` HTTP header layers, so pre-release builds cannot be indexed or crawled.

## [0.5.1] — 2026-04-16

Post-release fixes for entity and place discovery, updated data pipeline for new authority codes.

### Changed

- Place authority codes are now random 5-character alphanumeric strings (e.g. `nl-qfsbu`) generated by the backend, replacing the old sequential `nl-{id}` pattern. Entity codes changed similarly (e.g. `ne-da5jn`)
- Place explorer index reduced from ~6,900 to ~3,500 places by hiding coordinate-less singletons (places with no map coordinates and at most one linked document). Their detail pages remain accessible via direct links from descriptions
- Place data pipeline simplified: `place-index.json` and link shards key on `place_code` directly, with no numeric ID fallback layer
- Removed unused PMTiles generation and curated entity graph steps from the CI pipeline
- Eleventy heap raised from 6 GB to 7 GB for the larger dataset

### Added

- Hover tooltips on place explorer map markers: unclustered points show the place name and document count, clusters show the place count
- Viewport-scoped facet counts on the place explorer: facets reflect only places visible in the current map bounds when the viewport filter is active

### Fixed

- Place explorer field consistency: `place-index.json` outputs `latitude`/`longitude` directly instead of `lat`/`lon`, removing a fragile aliasing step on load
- Entity explorer: date facet now renders above primary function in the sidebar
- Entity explorer: overload guard runs the Pagefind search to get scoped facet counts, so facets still narrow when filters are applied
- Map world copies disabled (`renderWorldCopies: false`) on both the place explorer and place detail maps, preventing South American markers from appearing duplicated over Australia/Pacific
- Description pages link to places using `place_code` instead of hardcoded `nl-{id}`

## [0.5.0] — 2026-04-15

Entity and place discovery: every authority record now has a detail page, two new explorers surface them, and description pages link out to their linked entities and places.

### Added

- **Entity detail pages** at `/{entity_code}/` — ISAAR-CPF authority records for ~78,000 persons, corporate bodies, and families. Each page carries a segmented Timeline/Network-graph view of the entity's document appearances, role-filter pills, and lazy-loaded per-entity link shards
- **Place detail pages** at `/nl-{id}/` — authority records for ~6,900 geographic entities, with an always-visible MapLibre map (or an "Ubicación no disponible" notice when coordinates are missing), a sortable description list (chronological / alphabetical), and external authority links (Wikidata, Getty TGN, World Historical Gazetteer, HGIS de las Indias)
- **Entity explorer** at `/entidades/` — two-panel interface with a force-directed graph on one side and a Pagefind-backed facet search on the other. Selecting an entity loads an infinite bipartite graph (entity → document → entity) so visitors can keep pulling threads across the archive. Facets include entity type, primary function, date range, and role
- **Place explorer** at `/lugares/` — map-centric interface with clustered burgundy markers rendered from PMTiles. The sidebar lists places from Pagefind with facets for type, coordinate availability, and external authority presence, plus a viewport-scoped filter that restricts the list to places currently visible on the map
- **Description ↔ authority linking** — description pages now surface their linked entities and places as inline sections with roles, and emit Pagefind filter spans so the search page can narrow results to descriptions that mention a specific entity or place
- Function-principal facet modal on the entity explorer — searchable, alphabetically grouped with letter headers, to keep the 1,573-value facet navigable
- `/tiles/*` route on the Cloudflare Worker with HTTP Range support so the PMTiles JS library can fetch only the bytes it needs
- Three Pagefind indexes at build time: descriptions (`/pagefind/`), entities (`/pagefind-entities/`), and places (`/pagefind-places/`)
- Narrative headers and version footers across every source file in the codebase
- `escapeTemplate` filter that escapes `{{` and `{%` sequences in OCR text before the layout pass — fixes a build crash on descriptions with literal template syntax in scanned pages

### Changed

- Templates renamed to Spanish filenames to match URLs and the rest of the codebase: `entity.njk` → `entidad.njk`, `place.njk` → `lugar.njk`
- Site version bumped from 0.4.0 to 0.5.0
- Header navigation picks up a Browse dropdown grouping the three discovery surfaces (documents, entities, places)
- Breadcrumb partial adopts the burgundy and stone Tailwind colour tokens
- Build pipeline downloads the new entity and place exports from B2, pre-computes per-authority link shards and explorer index files, generates PMTiles from places, and uploads the tiles to the `zasqua-map-tiles` R2 bucket

### Fixed

- Entity explorer "Ver en explorador" button now renders burgundy instead of white-on-white
- Place explorer: facet checkboxes no longer revert after rapid clicks (generation counter guards against stale in-flight searches)
- Place explorer: map markers now sync with search and filter state; index clicks select on the map instead of navigating to the detail page
- Place detail page: removed the broken segmented map/timeline toggle (where `mapEl` was out of scope)
- Merged duplicate role pills on place detail pages — `subject` and `mentioned` both display as "Lugar mencionado" and now share a single pill
- Pagefind glob patterns in the build script corrected to match the actual URL structure (`ne-*/` and `nl-*/` rather than the non-existent `entidad/` and `lugar/`)

## [0.4.0] — 2026-03-25

New visual identity and 542 AHRB notarial volumes published on zasqua.org.

### Added

- New visual identity: DM Sans (UI), Crimson Text (body), burgundy/periwinkle/stone colour palette
- Branding assets: pomegranate logo lockup (`zasqua-3-burgundy-sm.svg`), new hero image
- Tailwind CSS v4 compilation step in CI build pipeline — `input.css` compiled at build time via GitHub Actions
- CSS token verification script (`scripts/check-css-tokens.sh`)
- 542 AHRB notarial volumes live at zasqua.org/co-ahrb/ with IIIF viewer links on digitised items

### Changed

- Header and footer redesigned with new visual identity
- Homepage hero section and masonry repository grid updated with new typography and colour tokens
- Repository page (Miller columns) updated with periwinkle selection highlight and burgundy links
- Description page updated with periwinkle level badges and burgundy links
- Search page updated with burgundy filter pills and periwinkle pagination
- Site version bumped from 0.3.2 to 0.4.0
- Total page count increased from ~104K to ~106K with AHRB data

## [0.3.2] — 2026-03-10

Migrated site hosting from Netlify to Cloudflare R2 + Worker, and replaced rclone with a parallel upload script for faster deploys.

### Added

- Custom 404 page
- Parallel R2 upload script (`scripts/upload-to-r2.py`) — 345 files/s at concurrency 100, full deploy in ~10 minutes (down from 2+ hours with rclone)

### Changed

- Site hosting migrated from Netlify to Cloudflare R2 + Worker — incremental deploys via rclone sync, edge caching via Cloudflare Cache API
- Deploy workflow rewritten to use parallel upload script instead of rclone

### Removed

- Netlify configuration (`netlify.toml`) and Netlify CLI deploy step

## [0.3.0] — 2026-02-21

Standards-based metadata publishing, description page improvements, and title improvement for 86K Colombian descriptions.

### Added

- Reutilisation section on all description pages — METS URL with copy button, IIIF manifest URL for digitised items, FAIR/IIIF/METS blurb with links
- Repository name as first linked field in description metadata (all levels)
- Reproduction conditions rewrite — three-part structure: catalogues (libre acceso), originals (where data exists), images (per-repository licence and contact)
- Location of copies field (ISAD 3.5.2) with per-repository digitisation credits
- Ancestor chain search filter — Pagefind `ancestor` filter indexes full hierarchy, enabling scoped search at any level
- "Buscar en esta coleccion" link on repository pages now uses ancestor filter
- Miller columns on container description pages — replaces two-level accordion with lazy-loaded Miller columns
- "Buscar en esta unidad" link on container pages using ancestor filter
- Footer version number display

### Changed

- IIIF manifest paths now use reference_code slug instead of object_idno
- Description page section order: Personas y entidades moved above Condiciones de acceso
- Description page layout: metadata column constrained to consistent width; children tree breaks out full-width below
- 86,049 Colombian description titles improved (ACC, AHR, AHRB, AHJCI) — truncated scope_content fragments replaced with proper archival titles

### Removed

- Children tree accordion (`children-tree.njk`) — replaced by Miller columns
- Build-time `_children` computation — children now fetched lazily from static JSON

### Fixed

- AHRB document title prefixes: documents within a legajo now display their own document number instead of the parent legajo number

## [0.2.0] — 2026-02-17

IIIF viewer integration, metadata display expansion, and full-text search in OCR content.

### Added

- TIFY v0.31.0 IIIF viewer on description pages with deep zoom, expand/fullscreen states, and thumbnails panel
- Self-hosted TIFY assets (no external CDN dependency)
- Bibliographic information section (ISAD(G)): imprint, edition, series, uniform title, section title, pages
- Access conditions section: reproduction conditions, language
- Related materials section: location of originals, related materials
- Notes section: finding aids, notes
- Country facet in search filters
- Thumbnails in search results loaded from IIIF tile sets
- OCR full-text search — 14,331 CDIP items indexed by Pagefind at 0.5 weight, capped at 15K characters with deduplication

### Fixed

- Mobile viewer: skip expanded state, show fullscreen button directly (expanded adds no value at mobile widths)
- Pipe-delimited metadata fields (extent, language) split into separate lines for display

## [0.1.0] — 2026-02-14

First release. Static archival discovery site at zasqua.org with 104K+ descriptions across 5 repositories.

### Added

- 11ty (Eleventy) static site with Nunjucks templates, built from pre-exported JSON data
- Pagefind client-side search with faceted filtering: repository, description level, hierarchical date (century/decade/year), digital status
- Search page with sort options (date, title, reference code, relevance), text filter chips with boolean operators (AND/NOT), scoped facet counts
- Browse prompt for large filter-only queries (>10K results) with estimated count
- Description page template with breadcrumb navigation, metadata display, and collapsible children tree
- Repository landing pages with fonds-level overview
- Pre-built static JSON for tree navigation (1,602 parent files)
- OCR text indexed with reduced weight for PE-BN collection (14,272 descriptions)
- Responsive design: hamburger menu at mobile breakpoint, collapsible filter panel with touch-friendly targets
- Parent filter in search — "see all" links in children trees filter search by parent reference code
- Repository abbreviations in search filter pills (via short_name)
- GitHub Actions CI/CD: build with Eleventy + Pagefind, deploy to Netlify via netlify-cli
- Data pipeline: downloads JSON from Backblaze B2 at build time, no runtime server dependency
