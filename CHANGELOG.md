# Changelog

## 0.8.3 — 2026-12-24

- Added a portable offline regression suite with a preserved Python reference analyzer, shared fixtures and continuous integration checks.
- Added Aquadynamic Fish Attractor #6533 with its NPC base price of 2 silver 50 copper per unit, exact application spell #8089 and exclusion from AH searches.

## 0.8.2 — 2026-11-30

- Removed the optional desktop scripts that opened the online analyzer.
- Added Elixir of Ogre's Strength #3391 with Strength #3164 mapping, its one-unit Alchemy recipe and ready-item AH search with Smart ingredient fallback.
- Added Honeycomb Delight and Spiced Berries with exact use-spell mappings, crafting recipes and Smart scan ingredient fallback; applied the ten-unit Honeycomb Delight yield and Timbermaw Honeycomb NPC price.
- Retained eligible item-specific food casts when a database-verified use spell identifies the item, while keeping generic food/drink observations outside automatic spending.
- Added Snowball #17202 with a fixed NPC base price of 20 copper per unit (five for 1 silver), exact use-spell mapping and exclusion from AH searches.
- Added five Ravencraft Saptas with exact effect mappings and BoP quest-exchange pricing; excluded finished Saptas from AH searches and added Timbermaw Sap and Essence of Undeath as ingredient searches.
- Added Compact Harvest Reaper Kit, Elixir of Rapid Growth and Smoked Desert Dumplings to AH searches, with crafting recipes and Sandworm Meat as a scan material.
- Added both Corrosive Poison ranks with NPC reagent costs outside AH searches; registered Wrathstone as conjured and mapped Mana Ruby to Replenish Mana #10058 without ingredient or AH costs.
- Assigned Soothing Spices its NPC base unit price and removed it from AH searches.
- Recognized uniquely identified buff effects corroborated by active-at-pull evidence without identity review; retained unknown use times and optional deduplicated initial estimates.
- Added Chronicle URL support for Capy, Ravencraft and Lunatic, with server-specific raid caches, saved origins and report links.
- Allowed loaded price scans across servers and realms, including ingredient estimates, while displaying the selected price realm.


## 0.8.1 — 2026-11-28

- Added an ORC shield favicon with SVG and PNG assets on the landing page and analyzer.
- Added a non-blocking price-age warning above the filters for scans older than three days, with capture date and rescan instructions.
- Excluded Extinguish / Gurubashi Mojo Madness boss-summoning evidence from personal consumable spending and quotation/review queues.
- Grouped selected-player PDF/TXT actions together, placed all-player actions below the selectors and made compact cards the default saved PDF layout.
- Added optional initial already-active estimates with per-player/item deduplication, recorded-use and manual-decision precedence, report annotations, explicit included/excluded export scope and saved report settings.
- Removed uniquely identified already-active consumables from identity review while retaining ambiguous and received-bandage protections.
- Made entire Overview spending rows clickable, with hover highlighting and native keyboard navigation.
- Preferred Major Healing Potion as an explicit estimate for timestamped Healing Potion #17534 casts with exactly Major Healing Potion and The McWeaksauce Classic as compatible candidates.
- Excluded isolated Summon Holy Mount Visual #31726 evidence from consumable spending and review queues while retaining direct consumable evidence and raw observations.
- Clarified received-bandage evidence without assigning the recipient an automatic consumable cost.
- Added a bottom-right Analyzer button and `/orc analyzer` command with a preselected, copyable web analyzer link.

## 0.8.0 — 2026-11-26

- Assigned Premium Chocolate its NPC base price of 7 silver per single-unit purchase and excluded it from AH searches.
- Removed unobtainable Crystal Infused Bandage from the catalog and spending, including older report evidence.
- Assigned Springy Rope its NPC base price of 85 copper per single-unit purchase and excluded it from AH searches.
- Added 151 researched crafting recipes and 117 supporting materials, excluding scrolls and Potion of Fervor.
- Added eleven verified NPC material unit prices, selected profession recipes over internal copies and retained oil charges and base/minimum displayed crafting yields.
- Expanded Full scan to 401 auctionable items while keeping Smart scan at 254 initial consumable searches with conditional ingredient fallback.
- Preferred Major Mana Potion as an explicit estimate for timestamped Restore Mana #17531 casts with exactly Major Mana Potion and Diet McWeaksauce as compatible candidates; retained alternatives and direct item identities.
- Restored circular class icons in the analyzer and PDF exports.
- Added Essence Mango as a BoP quest exchange (one Zandalar Honor Token yields ten) and Solid Sharpening Stone with its Solid Stone crafting ingredient.
- Identified otherwise unmapped Sharpen Blade IV (#9900) events as Solid Sharpening Stone, retaining effect-derived evidence rules and server-provided candidates.
- Embedded artwork for all 511 catalog items and nine classes, with a local vector fallback for missing images.
- Added numbered continuations for long player reports/cards and kept direct-only exports consistent with their value basis.
- Redesigned detailed PDFs and class-colored player cards; added all-player raid summaries with class icons and class-colored spending bars.
- Replaced pixelated currency artwork with copper-rounded values and small gold/silver/copper units; aligned TXT columns and added report context and evidence notes.
- Cached validated public Chronicle payloads in the browser for seven days per instance ID, reanalyzing them with current catalog data.
- Linked player names in Overview rankings and breakdown tables to their selected individual reports.
- Replaced Quick scan with Smart scan, searching finished consumables before requesting only needed recipe ingredients.
- Reused ingredient quotations, expanded missing crafted intermediates and supported alternative recipes with cycle protection.
- Added separate Consumables and Ingredients progress phases and recorded mode/phase in TXT exports.
- Applied smart fallback to Aux imports, migrated saved Quick scan preferences and retained legacy TXT import support.
- Loaded and packaged Recipes.lua for in-game ingredient planning.

## 0.7.1 — 2026-11-23

- Replaced the separate Scan button with Quick scan and Full scan buttons; the active button becomes Stop and blocks the other mode.
- Added dynamic start/stop tooltips to both scan buttons and explanations for Aux import and TXT export.

- Added saved Quick scan and Full scan choices, skipping ingredient-only AH searches in Quick scan while retaining dual-purpose consumables.
- Added `/orc scan quick` and `/orc scan full`, locked mode changes during scans and applied the same scope to Aux imports.
- Preserved separate completed snapshots even when consecutive scans start in the same second.
- Recorded scan mode in TXT snapshots and displayed it in the analyzer without merging previous ingredient quotations into a new Quick scan.

## 0.7.0 — 2026-11-23

- Ignored Dragon-Shaped Cookie cosmetic illusion observations in spending, usage summaries and review queues.
- Added Mana Citrine, all 15 Healthstone variants and Felstone as free class items excluded from AH searches.
- Added Sprouted Frond with a zero quest-reward valuation, retained quantities and manual price support.
- Added Aromatic Berries and its Survival recipe, with missing tradeable ingredients included in AH searches.
- Ignored Mudskunk Lure, companion collection actions, permanent armor kits and Tinyhoof's cosmetic balm in spending, usage summaries and review queues while retaining their evidence.
- Added all 22 ranks across Instant, Deadly, Wound, Crippling, Mind-numbing and Dissolvent poisons, with nine NPC-priced reagents and crafting recipes.
- Counted eligible poison applications in consumable spending, replacing the blanket poison exclusion; weapon proc charges do not divide dose prices.
- Excluded the supported poisons and NPC reagents from AH searches and normalized vial package prices to unit prices.
- Assigned zero harvest valuations to Whipper Root Tuber and Night Dragon's Breath while retaining use counts and manual price overrides.
- Added Hi-Explosive Bomb, Lesser Wizard Oil, Smoked Sagefish, Superior Mana Potion, Major Rejuvenation Potion, Tender Wolf Steak, Superior Healing Potion and Squid Eel Skewer to AH searches.
- Priced Lesser Wizard Oil per application using five applications per item.
- Added Whipper Root Tuber and Night Dragon's Breath as BoP consumables excluded from AH searches, retaining quantities and manual price support.
- Added Juicy Kezan Fruitcake, Lovely Apple and Delicious Birthday Cake as named candidates for the shared recovery effect, preserving ambiguous-use review.
- Excluded all three BoP items from AH searches; added the Kezan Fruitcake base vendor price and zero quest/gift valuations for the other two.

## 0.6.1 — 2026-11-23

- Corrected Simple Slingshot classification: each eligible use consumes one unit and contributes its quoted price to spending.

## 0.6.0 — 2026-11-23

- Removed Conjured Crystal Water from AH searches and marked it as a free conjured item.
- Added Ez-Thro Dynamite and Ez-Thro Dynamite II, all six Survival healing salves and Solid Weightstone to AH searches.
- Added a visible Chronicle attribution link.
- Redesigned the analyzer with Overview, Players, Prices, Evidence and History navigation, spending cards, rankings and category breakdowns.
- Added missing potions, elixirs, Merlot and all six standard scroll families at ranks I–IV to AH searches.
- Added Enriched Manna Biscuit at its base vendor price of 12 silver per biscuit (five for 60 silver).
- Included Simple Slingshot in AH searches while keeping tool activations outside consumable spending.
- Tracked Mana Ruby and Simple Slingshot activations separately from purchased consumables.
- Removed Stratholme Holy Water from AH searches and assigned a zero loot valuation while retaining usage counts.

## 0.5.0 — 2026-11-23

- Published a browser-only analyzer with direct Chronicle downloads, gzip/protobuf decoding and classification in a Web Worker.
- Read the shared Lua catalogs directly in the browser, removing Python from the user workflow.
- Replaced automatic local TXT discovery with manual price-file selection.
- Added individual and all-player TXT reports alongside PDFs, CSV and full JSON backups.
- Added automatic GitHub Pages deployment and installation ZIP packaging for versioned releases.

## 0.4.0 — 2026-11-21

- Added separate outside-catalog diagnostics and price-editor filters, retaining quantities and manual quotations.
- Added expandable price calculations with ingredient quantities, output yield, applications and quotation sources.
- Highlighted quotations older than seven days, including the oldest priced ingredient in recipe estimates.
- Added `/orc reset` to cancel scanning, clear known realm TXT prices to header-only exports, remove saved addon data and restore the default window position.
- Recognized cleared exports in the analyzer without restoring older scan prices.
- Opened the collector with last-scan information and instructions, showing quotation results only after a new scan and preserving live progress when reopened during scanning.
- Required Nampower's file-writing API for scanning and Aux imports, with a startup warning and disabled collector actions when unavailable.
- Restricted price imports to the TXT export, removing the SavedVariables Lua fallback and clarifying export failures.
- Persisted the in-game window position in SavedVariables while retaining internal price snapshots.
- Removed the redundant /orc toggle command while preserving the Scan/Stop button through the explicit scan and stop actions.
- Added ingredient recipes for `R.O.I.D.S.`, `Ground Scorpok Assay`, `Cerebral Cortex Compound` and `Gizzard Gum`, including the missing BoP Gizzard Gum catalog entry.
- Added all seven Juju recipes and the nine missing tradeable materials; excluded the quest consumables from AH/Aux searches.
- Ignored old AH/Aux quotations for non-auctionable items while preserving manual price overrides.
- Replaced the three-identical-coin Zanza approximation with one Honor Token valued through the cheapest fully quoted valid coin-set or bijou route.
- Added missing coins, bijous and the non-auctionable token to the shared catalog, and displayed the selected ingredient route in quotation sources.
- Added alternative-recipe support while preserving manual overrides, realm checks and saved-report snapshots.
- Corrected `Small Dream Shard` valuation to `Nordanaar Herbal Tea` (61675), added its catalog entry and excluded it from AH searches.
- Removed the ingredient recipe from `Tea with Sugar` (15723) and assigned a zero quest-reward valuation while preserving uses and manual overrides.
- Excluded the ten BoP recipe consumables from AH/Aux searches while retaining ingredient searches and recipe valuation.
- Excluded 15 BoP items from AH/Aux searches and added unit-normalized NPC base prices for 14 items, with manual overrides and explicit quotation sources.
- Valued Demonic Rune at zero temporarily while retaining recorded uses, without using the unconfirmed vendor quotation.
- Moved supplemental Chronicle item names to ItemNames.lua, removing the remaining runtime JSON data file.
- Made Catalog.lua and Recipes.lua the shared item/recipe sources, removing runtime JSON duplicates and the catalog generation step.
- Added restricted Lua data reading to the analyzer without executing Lua or requiring a Lua interpreter.
- Added `/orc help` to display all supported commands in game chat.
- Removed unused provenance annotations from the runtime catalog and ingredient recipes.
- Separate evidence-decision and missing-quotation queues, with a dedicated missing-price editor filter; retain identified quantities while excluding unknown costs.
- Limit Needs review to ambiguous identities, already-active effects, and effect-derived groups without an eligible use; keep accepted estimates and completed manual decisions in their dedicated views.

## 0.3.4 — 2026-11-21

- Default the spending chart to direct plus eligible effect-derived estimates, with a one-time migration of older direct-only defaults.
- Show the selected total and quotation coverage explicitly so effect-derived-only players do not appear to have no spending because of a hidden display mode.
- Select the current AH scan when importing a TXT instead of restoring a stale Aux selection.
- Disable price policies absent from the selected snapshot and choose an available policy when switching sources.

## 0.3.3 — 2026-11-21

- Fixed counting of repeated eligible kind-9 outside-combat consumable uses.
- Stopped promoting effect-derived groups to direct evidence merely because an active-at-pull snapshot supplied an item ID.
- Added human-readable evidence origins, separate item/spell names and IDs, and a supplemental candidate-name registry.
- Made time/encounter filters explicit and added a full-raid/pre-pull reset control.
- Added identified-use totals and improved detailed and compact PDF layouts.

## 0.3.2 — 2026-11-21

- Added readable realm/date/time metadata and optimized per-realm TXT snapshots without internal search lists, repeated item names or temporary samples.
- Kept class/conjured items and rogue poison applications in usage-only tracking, outside spending; similarly classified Innervate and collection actions.
- Replaced the dense player/item matrix with individual player reports showing only that player's recorded items.
- Added print-to-PDF controls for one or all players, with a new page for each player.
- Removed project references from the analyzer footer while retaining repository attribution.
- Open the browser through one operating-system handler and avoid reopening it when the analyzer server is already running.
- Show Complete in green, Incomplete in red, and unavailable quotations in orange in the collector panel.
- Simplified price export filenames to `OctoRaidCost_<realm>.txt`, shared by characters on that realm.

## 0.3.1 — 2026-11-19

- Reduced the in-game panel to 380×284 and raised it above auction windows.
- Unified Scan/Stop and added a live completed-item progress bar.
- Moved current-item progress into the panel and removed per-item chat messages.
- Added automatic/manual JSON-in-TXT price exports to Nampower's CustomData folder, beside separate Chronicle logs.
- Added Load latest TXT with realm matching and optional manual TXT selection.
- Retained SavedVariables fallback when the client cannot write TXT files.

## 0.3.0 — 2026-11-19

- Added a per-use evidence ledger, cast-derived estimates and exact-time direct/effect correlation.
- Kept observed spending separate from eligible estimates and manual review decisions.
- Added per-group candidate selection, quantity review, exclusion and reset with evidence details.
- Added encounter, boss/trash, kill/wipe, category and minute-range filters.
- Added category totals, saved-report comparisons, per-player history and shareable text exports.
- Added minimum/median scan pricing, cached Aux import and ten ingredient valuation recipes.
- Added quote coverage, price age and per-source explanations.
- Expanded the catalog to 262 AH searches and two nonmarket items.
- Added an in-game progress/status panel and Windows/Linux browser launchers.
- Moved full report storage to IndexedDB to avoid localStorage quota failures; preserved portable JSON backups and legacy report reading.

## 0.2.1 — 2026-11-17

- Separated generic food/drink evidence with a dedicated review filter.
- Identified compatible single-candidate effects without adding them to confirmed spending.
- Preserved multiple/conflicting candidates and already-active effects for review.

## 0.2.0 — 2026-11-17

- Expanded the AH catalog from 48 to 250 entries, with a shared JSON source and Lua generator.
- Added known oil charge counts and cost per application.
- Preserved the previous completed scan when starting a new scan.
- Excluded scan prices belonging to another realm.
- Persisted manual prices by realm and added saved reports with fixed price snapshots.
- Added JSON report backup/restore and evidence search.

## 0.1.0

- Added the AH scanner, Chronicle evidence importer, charts, player/item matrix, manual price editor and CSV export.
