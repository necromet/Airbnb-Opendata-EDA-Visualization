# Move & Paste Guide: NYC Airbnb Supply Explorer

Generated for **MemoLab** (hybrid mode). Active components in this package: `Callouts`, `Layout:bento`, `DuckDB SQL`, `KPI Cards`, `Tabs`, `Page Filters`, `Chart:stacked-bar`, `Chart:grouped-bar`, `Chart:horizontal-bar`, `Chart:area`, `Expandable Cards`, `Layout:columns-2`, `Pyodide Python`, `Tables`, `Checklists`.

## Step 1 — Stage Local Files First (If Listed Below)

### Datasets (Drop & Click "Import for analysis" Before Running SQL / Python)
- Drag `datasets/airbnb_listings.parquet` onto your MemoLab page and choose **Import for analysis** (not *Attach for readers*) -> loads table `"airbnb_listings"`. Or paste first and click the inline **Import** button on any SQL cell.
- Drag `datasets/airbnb_quality_audit.csv` onto your MemoLab page and choose **Import for analysis** (not *Attach for readers*) -> loads table `"airbnb_quality_audit"`. Or paste first and click the inline **Import** button on any SQL cell.

## Step 2 — Paste All Native MemoLab Components (`Cmd+V`)

### Option A: Visual Bridge (Recommended)
1. Open `00-COPY-TO-MEMOLAB.html` in your browser.
2. Click **Copy Entire Memo for MemoLab** (or click **Copy Section** on any individual `H2` section).
3. In MemoLab, click an **empty top-level line** of your page (outside any list, callout, toggle, or tab) and press **`Cmd+V`**.
   - This preserves `noteTabs`, `noteLayout` (`columns-2` / `columns-3` / `bento`), expandable `toggle` cards, `callout` blocks, DuckDB `sqlCell`s, all BI charts, KPIs, `noteFilter` controls, `pythonCell`s, merged tables, typography, and videos.
4. Click **Run All** in MemoLab to execute DuckDB SQL and Pyodide Python cells.

### Option B: macOS Terminal Clipboard Helper
Run `./copy-to-clipboard.sh` from inside this folder, then press **`Cmd+V`** onto an empty top-level line in MemoLab.

## Step 3 — Fallbacks & Portfolio Settings

- **Markdown fallback**: `02-memo.md` works with MemoLab **Import Markdown (.md)…** (keeps headings, callouts, `<details>` expandable cards, tables, and code blocks, without layouts/tabs/interactive SQL/Python cells).
- **Portfolio settings**: Copy the fields from `04-portfolio-settings.md` into MemoLab **Publish / Portfolio settings**, OR import `03-portfolio-draft.noteslab.json` first via **Import portfolio draft…** to prefill Portfolio settings, clear the body, and paste `00-COPY-TO-MEMOLAB.html` for the full interactive memo.

> Do **not** upload or paste `_private/verification-log.md` — it contains internal review citations only.
