# OctoRaidCost

OctoRaidCost estimates the gold value of consumables used by each player in a Vanilla 1.12 raid. Collect prices in game, load a Chronicle raid in the analyzer, and review the quantities, costs and individual player reports.

The amounts represent estimated replacement costs, not what players actually paid. The addon and analyzer interface are in English.

## Requirements

- An English client.
- **Nampower enabled in the game client.** Installing its settings addon alone is not enough.
- A current Chrome, Edge or Firefox browser. The analyzer runs online without Python or other installations.
- An internet connection to load a raid published on a supported Chronicle server.
- **Aux is optional**, for importing its cached market prices.

## Install

1. Download `OctoRaidCost.zip` from the [latest release](https://github.com/thetimel3ss/OctoRaidCost/releases/latest).
2. Extract the `OctoRaidCost` folder into your game's `Interface/AddOns/` directory.
3. Enable OctoRaidCost in the character selection addon list.
4. Restart the game after installing or updating.
5. In game, type `/orc` to open the window.

You do not need to edit any addon files to use it.

## 1. Collect prices

1. Open an Auction House and type `/orc`.
2. Click **Smart scan** (consumables, then needed ingredients) or **Full scan** (consumables and ingredients). The clicked button changes to **Stop**, and the other scan button is disabled until the scan ends.
3. Keep the Auction House open and avoid other auction searches until it finishes.
4. Wait for **Complete**. Prices are exported automatically.

The window opens with instructions and the last scan time. Progress and quotation results appear when you start a new scan.

- **Complete** means all catalog searches finished. Some items can still be unavailable.
- **Unavailable** means no usable buyout quotation was found for an item.
- **Incomplete** means the scan stopped before finishing. Collected prices are retained, along with the previous complete scan when available.

To export again without scanning, click **Export TXT**. No `/reload` is needed for export.

Your price file is saved here:

```text
<WoW>/CustomData/OctoRaidCost_<realm>.txt
```

Each export replaces the file for that realm. Characters on the same realm share this filename. Chronicle logs are separate files and are not changed by OctoRaidCost.

### Optional: use Aux prices

Click **Import Aux** to capture prices already stored by Aux. This also exports the TXT. It does not load a TXT file or perform a new AH scan; refresh prices in Aux first if necessary.

## 2. Open the analyzer

Open **[OctoRaidCost Online](https://thetimel3ss.github.io/OctoRaidCost/)** in your browser. There is no server to start and no Python installation is required.

## 3. Load the raid and prices

1. Paste an Octo, Capy, Ravencraft or Lunatic Chronicle instance URL and click **Load raid**. The analyzer detects the server from the link; an ID without a full URL defaults to Octo.
2. Under **Price TXT from CustomData**, select `OctoRaidCost_<realm>.txt` from your game's `CustomData` folder.
3. Check the realm, scan status, quotation coverage and price age before reviewing spending.

You select the file yourself; the page cannot automatically search your game folder. Prices are read on your device and are not uploaded to GitHub or Chronicle. Only the raid download contacts Chronicle.

The analyzer accepts `octo.chronicleclassic.com`, `capy.chronicleclassic.com`, `ravencraft.chronicleclassic.com` and `lunatic.chronicleclassic.com`. Cache and saved raid origins are separated by server. Older saved reports without an origin are treated as Octo reports.

Loaded prices can be applied to any server or realm for comparison and testing. The selected scan remains the price basis, even when its realm differs from the raid. The shared catalog, recipes and fixed NPC prices currently use the Octo baseline; server-specific differences have not yet been validated. Addon installation and in-game scanning on other clients are not implied by analyzer support.

Import only the OctoRaidCost price TXT. Chronicle combat logs and SavedVariables Lua files are not price imports.

## 4. Review the results

The default spending total includes direct item evidence and eligible estimates. Repeated identified uses accumulate quantity and cost.

| Label | Meaning and action |
| --- | --- |
| **Direct item evidence** | The log directly identifies the item and a timestamped use. |
| **Effect-derived** | A recorded effect identifies an eligible estimated use. Its cost is shown separately from direct evidence. |
| **Needs review** | The item or a new use cannot be established automatically. Inspect the evidence before choosing an item and quantity, or excluding it. |
| **Unknown / missing quotation** | The quantity is retained, but its cost is excluded from monetary totals until a price is available. |
| **Outside catalog** | The log identifies an item that the addon does not search. You can enter its price manually. |
| **Usage only** | The action is counted separately from spending, such as conjured stones and Innervate. |

Use **Pending decisions** to review unresolved evidence or fill missing quotations. An identified item without a price does not need another identity decision.

The log can omit uses or record effects shared by several items. An already-active buff does not automatically count as a new consumption, so the report may not account for every item used.

### Prices

Choose **Minimum buyout**, **Scan median**, or **Aux historical** when available. NPC and supported ingredient valuations are applied automatically to the corresponding items.

- Enter a **manual price** in gold per whole item to override the automatic quotation. Clear the field to restore automatic pricing.
- Check **Charges** for items with multiple applications.
- Expand **Price calculation** to see the source, ingredient quantities, output quantity and cost per application.
- Use the price-editor filters to find missing prices, items outside the catalog or quotations older than seven days.
- Refresh old market prices with a new scan. Age warnings do not remove the existing quotations.

Unknown prices are not treated as free items. Some items have an explicit zero valuation; this is shown in their price source.

### Filters

Filter by player, category, encounter, bosses/trash, kills/wipes or time range. Use **Full raid / include pre-pull** to restore the full period while keeping the selected player.

Time values are minutes relative to the first encounter. A start of `0` excludes uses recorded before that encounter; leave the time fields empty to include recorded pre-pull uses.

To get the analyzer link in game, click **Analyzer** at the bottom-right of the `/orc` window or type `/orc analyzer`. The link is selected automatically: press **Ctrl+C**, then paste it into your browser. This works without opening the Auction House or running a scan.

## Reports, PDFs and backups

- **Player reports** lists only the selected player's recorded consumables.
- **Download TXT — this player** or **Download TXT — all players** saves aligned quantities, costs, evidence classifications and usage-only actions as readable text.
- **Save PDF — this player** or **Save PDF — all players** opens the browser print dialog. Choose **Save as PDF**. Select detailed pages or compact cards; printing follows the active filters.
- **Export CSV** saves the eligible consumable rows under the current filters.
- **Download share summary** saves a readable text summary.
- **Save report** keeps a snapshot with its prices and review decisions. You can reopen it or compare reports from the same Chronicle server and realm.
- **Download JSON** creates a portable report backup. **Restore JSON** opens that backup later.

Browser history is local to the browser and analyzer address. To move reports from the previous local analyzer, use **Download JSON** there and **Restore JSON** on the online page. Download backups before clearing browser data or changing browsers. Older saved reports retain their original analysis; reload the Chronicle raid to use updated analysis rules.

## Commands

| Command | Action |
| --- | --- |
| `/orc` | Open or close the window. |
| `/orc help` | Show the commands in game chat. |
| `/orc analyzer` | Show the web analyzer link for copying. |
| `/orc scan` | Start an AH scan. |
| `/orc stop` | Stop the current scan. |
| `/orc export` | Export the current prices to TXT. |
| `/orc aux` | Import Aux cached prices and export them. |
| `/orc status` | Show scan status in chat. |
| `/orc reset` | Clear saved addon data and known realm price TXT files, and restore the default window position. |

### Reset

Use `/orc reset` when you want to start over. It stops the scan, removes stored prices and window settings, and replaces the known realm TXT exports with headers containing no prices. The analyzer will request a new scan when you import a cleared file.

If reset reports a file-writing failure, fix the problem and run `/orc reset` again. Saved addon data is retained when clearing the TXT fails. Browser report history, manual prices and downloaded backups are separate and are not cleared by this command.

## Troubleshooting

| Problem | What to do |
| --- | --- |
| **Nampower required** | Enable Nampower in the client and restart WoW. |
| Scan does not start | Open the Auction House and check that Nampower is available. |
| Scan is incomplete | Keep the AH open, avoid other searches, and scan again. |
| TXT export fails | Check Nampower and write permissions for the game folder, then retry **Export TXT**. |
| Price TXT is not found | Click **Export TXT** in game, then select the realm file in `CustomData`. |
| TXT was cleared | Run a new scan or use **Import Aux**, then load the new TXT. |
| Raid does not load | Check the Chronicle URL and your connection. Use an updated browser and retry if Chronicle is temporarily unavailable. |
| Prices show **Unknown** | Check quotation coverage and ingredients; rescan or enter a manual price. |
| A player shows zero spending | Check active filters, the direct/estimated display setting and missing prices. |
| Window position needs restoring | `/orc reset` restores it, but also clears the addon's stored prices and TXT exports. |

## Navigate the analyzer

Use **Overview** for raid totals, player rankings and spending composition. Click anywhere on a player’s highlighted ranking row, or their name in the complete breakdown to open **Players** with that player selected. Open **Players** for individual reports and PDF/TXT exports, **Prices** for quotations and manual prices, **Evidence** for ambiguous uses, and **History** for saved reports and backups. Filters and general exports remain available under **Filters & exports**.

NPC prices use base prices before reputation discounts. Enriched Manna Biscuit is valued at 12 silver each (five for 60 silver). Stratholme Holy Water uses a zero loot valuation; its uses remain counted. Mana Ruby (Replenish Mana #10058) and Wrathstone uses appear separately from consumable spending; both are conjured, excluded from AH searches and have no ingredient recipes. Simple Slingshot is consumed on use and is valued per unit using its AH quotation. Update the addon and run a new AH scan to collect prices for newly added tradeable items.

Rogue poisons use crafting costs from fixed NPC reagent prices, before reputation discounts. All seven poison families, including both Corrosive Poison ranks, and their ranks are supported without an AH scan. Each eligible weapon application consumes one dose; charges on the poisoned weapon are not extra applications. Already-active effects and ambiguous uses do not automatically add costs. Manual item or ingredient prices can override these estimates.

Mana Citrine, Healthstones and Felstone are tracked as free class items. Sprouted Frond uses a zero quest-reward valuation. Boss-summoning lures, companion collection actions, the supported permanent armor kits and Tinyhoof's cosmetic balm are excluded from spending and usage summaries; their original evidence remains available. Aromatic Berries can use an AH quotation or its Survival ingredient recipe.

## Scan modes

**Smart scan** is the default. It searches ready consumables first, then only the ingredients needed for recipes whose finished item has no quotation. Materials are searched once and reused across recipes. For a crafted ingredient, it first checks the item itself and expands its recipe only if necessary. Items with fixed NPC or zero valuations do not need AH searches.

The current catalog starts Smart scan with **260 consumables**. Compact Harvest Reaper Kit, Elixir of Rapid Growth and Smoked Desert Dumplings are included; their auctionable ingredients are requested only when the finished item lacks a price. Sandworm Meat is an ingredient-only search. Corrosive Poison uses NPC reagents, and conjured items do not trigger ingredient searches.

**Full scan** searches all **410** registered auctionable consumables and ingredients. Both buttons become **Stop** while active and block the other mode. Hover over buttons for explanations. Smart scan progress shows **Consumables**, then **Ingredients**; the ingredient total can grow when intermediate recipes need to be expanded.

The last used mode is saved. Existing Quick scan settings migrate to Smart scan; an explicitly saved Full scan preference remains Full scan. Use `/orc scan smart`, `/orc scan full` or `/orc scan` to reuse the selection. Aux imports use the same fallback logic on their cached quotations.

Both modes overwrite the same realm TXT filename, recording the mode and phase. Previous complete snapshots remain separate; old ingredient quotations are not silently merged. Legacy Quick scan TXT files can still be imported. Fixed NPC prices and manual overrides remain available. `/orc reset` restores Smart scan.

Supported recipes cover Alchemy, Cooking, Engineering, Survival, First Aid, Enchanting and Blacksmithing. Oils are valued per application; crafting yield and application charges are separate. Verified NPC materials use base unit prices and are excluded from AH searches. Scrolls and Potion of Fervor have no registered crafting recipes; their finished items can still use AH prices. Crystal Infused Bandage is unobtainable and excluded from AH searches and consumable spending.

Recipe estimates use the base output displayed in the database and do not assume extra crafting procs. Iron Grenade and EZ-Thro Dynamite explicitly use the minimum displayed yield. Springy Rope uses the NPC base price of 85 copper per unit (one per purchase). Premium Chocolate uses the NPC base price of 7 silver per unit (one per purchase), outside AH searches.

Fallback only covers supported recipes. Smart scan can approach Full scan's search count when many finished items are unavailable or BoP recipes need their ingredients.

Smart scan also evaluates registered ingredient routes for BoP consumables. The BoP item itself is excluded from AH searches; tradeable materials are searched when necessary. Free or fixed-price items do not trigger ingredient searches, and registered NPC ingredient prices need no AH search.

### Reports and artwork

Player reports show only that player's identified consumables. Use **Save PDF** for the detailed report or compact cards; all-player PDFs include a raid summary. Detailed reports start each player on a new page and continue onto another page when necessary. TXT reports include raid context, aligned quantities/costs and an evidence legend (D = direct, E = estimated). Values are rounded to copper, and unknown prices remain explicitly unpriced. **Value basis** selects direct evidence alone or direct plus eligible estimates for report totals and item lists. Longer reports/cards continue with a part number; repeated player totals on continued pages are not additional spending.

Item artwork is bundled from the [OctoWoW database](https://octowow.st/db/), with class artwork sourced through Wowhead/ZAM. A neutral bag replaces missing item artwork. No image requests are sent to those services while using the analyzer.

Public Chronicle instance metadata and consumable payloads are cached locally for up to seven days, keyed by instance ID. Reparsed raids have a new ID. Prices, manual overrides and review decisions are not part of this cache. If browser storage is unavailable, raids load normally over the network. Clear site data in your browser to remove the cache; this also removes local settings and saved reports.

For **Restore Mana (#17531)** casts with a recorded use time and exactly **Major Mana Potion / Diet McWeaksauce** as compatible candidates, ORC prefers Major Mana Potion as an estimate. The Evidence page explains this preference and retains both candidates. It does not establish which item was actually used. Direct item IDs take priority; other ambiguous effects and already-active buffs do not use this preference. Manual review can replace or exclude the estimate.

For **Healing Potion (#17534)** with exactly **Major Healing Potion / The McWeaksauce Classic** as compatible candidates, the same timestamped cast/out-of-combat preference selects Major Healing Potion as an estimate. Cast and healing evidence for one use do not count as two uses. Direct item IDs and manual review retain priority.

**Summon Holy Mount Visual (#31726)** is shared by mount/cosmetic actions and does not establish consumable use. Visual-only evidence is excluded from spending and the review queue; raw evidence remains available. A bandage buff received by a player does not prove that player consumed the bandage: without their own recorded cast/use it remains uncounted until reviewed.

### Already-active consumables

**Include already-active consumables** under **Filters & exports** is off by default. With **Direct + eligible estimates**, it can add one estimated initial use per player/item when an already-active effect uniquely identifies the item. Repeated pull snapshots do not add more uses. A recorded use before or around the first observation prevents an additional initial estimate; later recorded reuses still count. Manual decisions take priority. Unknown prices remain unpriced.

Identified already-active consumables no longer require an identity review. They remain visible in **Already active** evidence. Ambiguous effects and received bandage effects retain their existing review protections. All PDF layouts and TXT exports explicitly state **Already-active: included/excluded** in their scope. Excluded active observations add no initial uses or costs; recorded uses of the same item remain included. Reports mark included initial uses as **already active**; TXT uses **A** in the evidence column. The filter uses the first observation time for these estimates, because the actual consumption time is unknown. Report backups retain the option; older backups restore it as disabled.

**Compact player cards** is the default PDF layout. Selected-player PDF/TXT actions sit together; all-player actions sit below the report dropdowns. Your layout selection is remembered locally.

Boss-summoning actions such as **Extinguish / Gurubashi Mojo Madness (#19931)** and Mudskunk Lure remain outside personal consumable spending and quotation/review queues. Their raw evidence is retained.

### Old price exports

If the selected price scan is more than three days old, an informational warning appears below the raid/TXT loading panel, before the filters, in every view. It shows the capture date and recommends a new AH scan with `/orc`, followed by loading the updated TXT from `CustomData`. There are no warning buttons and analysis remains available with the current prices. The warning disappears when a recent scan is selected or imported.

Age is measured from the capture timestamp inside the TXT, not the file's modification date. Raid dates and analyzer versions do not affect this warning; older snapshots may still be used for historical reports. An unknown capture date remains labeled as unknown. A fresh Aux import does not prove its historical market observations are recent.

### Identified effects with unknown use time

A uniquely identified buff application corroborated by active-at-pull evidence is shown as **Identified effect · Use time unknown**. It does not require identity review and does not prove a new consumption at the buff timestamp. Enable **Include already-active consumables** to include at most one initial estimated unit per player/item. Repeated buff observations do not add uses; separately recorded later uses remain eligible. Ambiguous effects, received bandages and heal-only evidence retain their existing protections. Reload the Chronicle link to apply updated evidence rules to older saved reports.

### Saptas (Ravencraft database)

Sapta of Communion, Harmony, Kinship, Resilience and Tranquility are BoP rewards from repeatable Grathnol quests. They are not searched on the AH. Each exchange produces one Sapta from one Timbermaw Sap plus one Icecap, Heart of the Wild, Sungrass, Essence of Undeath or Elemental Air, respectively. The analyzer estimates their cost from these materials. Timbermaw Sap and Essence of Undeath are ingredient searches: Full scan includes them; Smart scan requests them for the supported quest exchanges. Spell mappings and exchange requirements use the Ravencraft database; availability on other servers has not been verified.

Snowball (#17202) uses the NPC base price of **20 copper per unit** (five for 1 silver), before discounts. It is excluded from AH searches, and each eligible recorded use is valued as one unit.

Honeycomb Delight and Spiced Berries are included in ready-item AH searches. Honeycomb Delight is valued per unit from one Timbermaw Honeycomb plus one Timbermaw Sap, divided by ten output units. Timbermaw Honeycomb uses the NPC base price of 50 silver per unit. Spiced Berries produces one unit from one Sour Mountain Berry, one Remedy Herbs and two Hot Spices. Smart scan requests auctionable ingredients when finished-item prices are unavailable; NPC ingredients do not require AH searches.

Elixir of Ogre's Strength (#3391) is identified by Strength #3164. Its Alchemy recipe produces one unit from one Earthroot, one Kingsblood and one Leaded Vial. Smart scan prefers the finished-item quotation and searches its auctionable ingredients only when that quotation is unavailable.

Aquadynamic Fish Attractor (#6533) uses the NPC base price of 2 silver 50 copper per unit, before discounts. Each eligible recorded application consumes one unit. It is excluded from AH searches and does not trigger ingredient searches.
