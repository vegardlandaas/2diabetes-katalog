# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository layout

The repository tracks the plugin as a **distribution ZIP** at the root
(`2diabetes-katalog-matvarer-1.4.1.zip`), not as loose source files. There is
no build system, no `composer.json`, no `package.json`, no test suite, and no
linter config. To work on the code:

```bash
unzip -o 2diabetes-katalog-matvarer-*.zip      # extract into ./2diabetes-katalog-matvarer/
# edit files under 2diabetes-katalog-matvarer/
cd 2diabetes-katalog-matvarer && zip -r ../2diabetes-katalog-matvarer-X.Y.Z.zip . && cd ..
```

When committing changes, regenerate the ZIP so the tracked artifact stays in
sync with the source. The ZIP filename version (`1.4.1`) and the PHP version
constants (`TD2DM_VERSION` / plugin header `Version`) are currently out of sync
— bump them together when releasing.

## What this is

WordPress plugin (PHP 8.1+, WP 6.5+) called **2diabetes Katalog Matvarer**.
It maintains a product catalog (food items with EANs, brand, Oda link,
price-per-kg/l), exposes a public REST API, renders products via a shortcode,
and includes a "Discovery" subsystem that ingests product suggestions from a
remote 2diabetes feed into an admin inbox for triage.

All user-facing strings are **Norwegian bokmål**. Text domain:
`2diabetes-katalog-matvarer`.

## Architecture

### Bootstrap and loading

`2diabetes-katalog-matvarer.php` is the single entry point. It:

1. Defines constants `TD2DM_VERSION`, `TD2DM_SLUG`, `TD2DM_PATH`, `TD2DM_URL`.
2. Declares three feature flags (overridable via `wp-config.php`):
   `TD2DM_ENABLE_EXPORT`, `TD2DM_ENABLE_IMPORT`, `TD2DM_ENABLE_DISCOVERY`.
3. On activation: runs `Migrations::run()` and schedules the daily
   `td2dm_discovery_cron` event (if discovery is enabled).
4. On `plugins_loaded`: **manually `require_once`s every class file** — there
   is no autoloader. When you add a new class under `src/`, add a matching
   `require_once` here, gated by the appropriate feature flag.

Namespace `TD2DM\` maps informally to `src/` (e.g. `TD2DM\Admin\Menu` lives at
`src/Admin/Menu.php`). Keep this convention when adding files.

### Database schema (custom tables, not CPTs)

Created in `src/Db/Migrations.php` via `dbDelta`. Tables are prefixed with
`$wpdb->prefix . '2d_'`:

- `2d_products` — catalog rows; `slug` is unique; `unit ENUM('kg','l')`;
  `price_per_unit` is `INT UNSIGNED` (whole kroner).
- `2d_product_eans` — N EANs per product, `ean` globally unique, FK to
  products with `ON DELETE CASCADE`.
- `2d_discoveries` — inbox of remote suggestions; `idempotency_key` is unique
  and computed in `DiscoveryService::idempotency_key()` from
  `source|source_id|site_url|slug|eans`. Status flow:
  `new → accepted | merged | ignored`.

`Migrations::run()` also runs ad-hoc `ALTER TABLE` hardening for older
installs (price type, `brand_url` column). Add similar guards rather than
relying solely on `dbDelta` when changing column types.

`uninstall` deliberately **does not drop tables** (`td2dm_uninstall()` is a
no-op) — data is preserved across reinstalls.

### REST API (`/wp-json/2d/v1/...`)

- `src/Api/Routes.php` → `GET /products` (public, `__return_true`). Supports
  `q`, `category`, `status`, `page`, `per_page`, `orderby`, `order`,
  `with_eans`. Allowed `orderby` columns are whitelisted; anything else falls
  back to `name`.
- `src/Api/DiscoveryRoutes.php` → `GET /discovery` (public). Reads WordPress
  posts/pages, extracts brand / EANs / Oda URL from post meta (with a regex
  fallback for EANs in post content), and emits a feed payload consumed by
  the Discovery subsystem. The category list filter is
  `td2dm_discovery_categories`.

Both endpoints set `Cache-Control: max-age=...` and return paginated payloads
of shape `{ total, page, per_page, items }`.

### Discovery subsystem

`src/Discovery/DiscoveryService.php` is the cron entry point
(`cron_discover()` → `fetch_and_store([])`). It HTTP-GETs the local site's
own `/wp-json/2d/v1/discovery` endpoint (a self-call via `home_url()`),
upserts into `2d_discoveries` keyed by `idempotency_key`, and never
overwrites a row whose status is `accepted`/`merged`/`ignored` (currently
guarded only by not touching `status` in the `UPDATE`).

`src/Discovery/Adapters/TwoDiabetesRestAdapter.php` is a deliberate
placeholder for future external sources.

`src/Admin/DiscoveryInboxPage.php` renders the inbox and handles the
`admin-post.php` actions `td2dm_discovery_{fetch_now,accept,merge,ignore}`.
"Accept" inserts a new product (and merges instead if the slug already
exists); "Merge" attaches EANs to an existing product by ID.

### Admin UI

Top-level menu slug `2d-katalog`. Submenus are registered in
`src/Admin/Menu.php` and gated by the same feature flags. All admin handlers:

- Check `current_user_can('manage_options')`.
- Use `wp_nonce_field` / `check_admin_referer` with action-specific nonces
  (`td2dm_save_product`, `td2dm_delete`, `td2dm_export`, `td2dm_import`,
  `td2dm_discovery_{accept,merge,ignore,fetch_now}`).
- Submit to `admin-post.php` with a hidden `action` field matching the
  `admin_post_<action>` hook in the bootstrap.

`ProductEditPage.php` and `ProductListPage.php` are intentionally written as
single-line monoliths — preserve that style only if matching surrounding
code; prefer readable formatting for new files.

### Shortcode

`[2d_product slug="..." | id="..." | ean="..." | product="..."]` →
`src/Shortcodes/ProductShortcode.php`. Resolution prefers the explicit
attribute, then falls back to interpreting the bare `product` value as
EAN / numeric ID / slug. Output is cached per-key in a transient
`td2dk_prod_<md5>` for 12 hours.

### Cache invalidation

`Helpers::flush_product_cache($product_id)` clears **all**
`_transient_td2dk_prod_*` entries (the `$product_id` argument is ignored).
Any write path that changes product data calls this — keep doing so.

### CSV import/export

- `src/Admin/ExportPage.php` streams CSV (UTF-8 BOM, `,` or `;` delimiter)
  via a generator in 2000-row pages. Header columns include `brand_url` and
  comma-separated `eans`.
- `src/Import/CsvImporter.php` requires headers
  `name,slug,brand,category,status,unit,price_per_unit,site_url,oda_url,eans`
  (and treats `brand_url` as optional). Supports dry-run and an optional
  "sync EANs" mode that deletes EANs not present in the CSV row. Upserts by
  `slug`.

## Conventions and gotchas

- **Sanitize via `Helpers`**: use `Helpers::sanitize_price_int`,
  `sanitize_unit`, `sanitize_status`, `valid_ean` instead of re-implementing
  validation. Status is restricted to `active|inactive|discontinued`; unit
  to `kg|l`; EAN to 8–14 digits.
- **All SQL goes through `$wpdb->prepare`** with `%s`/`%d` placeholders. The
  existing code uses the `call_user_func_array([$wpdb,'prepare'], ...)`
  pattern when the placeholder count is dynamic — match it for parity.
- **Known bug to watch for**: several files contain
  `$wpdb->prefix + '2d_product_eans'` (PHP string-concat written with `+`
  instead of `.`). Locations include
  `src/Admin/ProductEditPage.php`, `src/Admin/DiscoveryInboxPage.php`
  (`handle_accept`, `handle_ignore`), `src/Shortcodes/ProductShortcode.php`,
  `src/Import/CsvImporter.php`. These evaluate to `0` and silently break
  table-name resolution. Fix to `.` when touching nearby code.
- **Self-call in discovery**: `DiscoveryService::fetch_and_store` calls
  `home_url('/wp-json/2d/v1/discovery')` over HTTP. Local-dev environments
  that can't loopback to themselves (or that gate REST behind auth) will
  silently return zero items.
- **Norwegian copy**: keep new user-facing strings in Norwegian bokmål and
  wrapped in `__()` / `_e()` with the `2diabetes-katalog-matvarer` text
  domain.
- **Feature-flag gating**: when adding admin pages, REST routes, cron hooks,
  or `admin_post_*` handlers, register them inside the corresponding
  `if (TD2DM_ENABLE_*)` block in the main plugin file so installs with the
  feature disabled don't load the code.

## Versioning

Update in lockstep when releasing:

- `Version:` header and `TD2DM_VERSION` constant in
  `2diabetes-katalog-matvarer.php`.
- The distribution ZIP filename at repo root.
