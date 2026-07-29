---
title: DSpace 6 and 7 route rules (Anubis)
---

# DSpace 6 and 7 behind Anubis

This guide is for **repository operators** who run [DSpace](https://dspace.org/) **6** (JSPUI and/or XMLUI) and/or **7** (Angular UI + REST) behind [Anubis](https://github.com/TecharoHQ/anubis). It explains a small set of **bot policy rules** that:

- **ALLOW** machine-friendly and UI-critical paths (REST, OAI-PMH, SWORD, sitemaps, static assets, D6 `/browse?type=…`, D7 `/browse/…` by path).
- Leave expensive UI views (`/`, `/search/…`, D6 Discovery) to browser **thresholds** (typically PoW difficulty 4) so **one JWT cookie** works site-wide.

The behaviour matches the YAML under `data/common/dspace-routes*.yaml` in this fork; the **share pack** below uses **English comments** so you can copy it to colleagues without translating headers.

## Why rule order matters

Anubis walks the `bots:` list in order. The **first matching rule wins**. For DSpace you must:

1. **ALLOW** DSpace 7 `/server/api`, Shibboleth (`/Shibboleth.sso/…`), OAI, SWORD, sitemaps, and path-based `/browse/…` before anything that might challenge them.
2. **Do not** put a path-specific CHALLENGE on D6 Discovery/JSPUI (`/discover`, `/search-filter`, …) or on the site home `/`; leave them to browser **thresholds** so one cookie works site-wide. Keep D6 `/browse?type=…` ALLOW (CEL) **before** rules that match `/search…`, so `/search-filter` (D6) is not mistaken for `/search` (D7 Angular).
3. **Do not** put a path-specific CHALLENGE on D7 `/search` either (same cookie / threshold model). The former `dspace-routes-d7-ui-challenge.yaml` fragment was removed for that reason.

If you change this order, you may break OAI harvesters, the Angular UI, or D6 Discovery.

## DSpace URL patterns covered

| Area | Typical paths | Action here |
|------|----------------|-------------|
| D7 REST / SSR API | `/server/api/…` | ALLOW |
| Shibboleth SP (SAML login) | `/Shibboleth.sso/…` | ALLOW |
| D7 WebJars / HAL | `/server/webjars/…`, `/server` | ALLOW |
| OAI-PMH | `/server/oai`, `/oai` | ALLOW |
| SWORD | `/sword`, `/swordv2`, `/server/sword…` | ALLOW |
| Signposting | `/signposting/…` | ALLOW |
| Sitemaps | `/sitemap*.xml`, `/server/sitemaps/…` | ALLOW |
| D7 Angular browse (path) | `/browse`, `/browse/title`, … | ALLOW |
| D6 JSPUI browse (query) | `/browse?type=title` (etc.) | ALLOW (CEL: `type` present and non-empty) |
| Site home | `/` | thresholds (no path ALLOW) |
| D6 XMLUI Discovery | `/search-filter`, `/discover`, `/browse-discovery`, `/recent-submissions` (+ under `/handle/…/`) | thresholds (no path rule) |
| D6 JSPUI search | `/simple-search`, `/advanced-search`, `/community-list`, `/subject-search`, `/open-search` | thresholds (no path rule) |
| D7 Angular search | `/search`, `/search/…` | thresholds (no path rule) |
| D7 browse in context | `/communities/…/browse`, `/collections/…/browse` | thresholds (no path rule) |

Browser thresholds (e.g. `generic-browser` WEIGH → `moderate-suspicion`) typically use `algorithm: fast` and `difficulty: 4`, matching `DIFFICULTY`.

## ALLOW whitelist (crawlers, Google, monitoring)

Before DSpace route rules, our production policy (`policies/dspace.yaml`) imports an **ALLOW whitelist** so legitimate crawlers and checks are not challenged. **Order matters:** Better Stack first, then search engines, then Google extras, then academic bots, then DSpace routes.

| Import / file | Purpose |
|---------------|---------|
| `better-stack-uptime-eu.yaml` | Better Stack monitors: ALLOW on `/` and `/home` only (CEL: path + User-Agent). |
| `(data)/crawlers/_allow-good.yaml` | Meta-import: Googlebot, Bingbot, DuckDuckBot, Internet Archive, Applebot, Qwant, Kagi, Marginalia, Mojeek, Common Crawl, Wikimedia Citoid, Yandex (ships inside Anubis). |
| `allow-google-search-ipv4.yaml` | Extra Google IPv4 ranges ALLOW without matching the full googlebot UA rule. |
| `allow-google-site-verification.yaml` | Search Console file `/google<token>.html` + `Google-Site-Verification` UA. |
| `allow-googlebot-xff-fcrdns.yaml` | Googlebot when the crawler IP is only in `X-Forwarded-For` (FCrDNS on first hop). |
| `academic-bots.yaml` | Scholar, Crossref, Unpaywall, CORE, Semantic Scholar, OpenAIRE, BASE, RECOLECTA, Dimensions. |
| [`dspace-whitelist-custom-combined.yaml`](/share/dspace-6-7-anubis-routes/dspace-whitelist-custom-combined.yaml) | All custom rules above in one file (still add `_allow-good` from `(data)/`). |

After DSpace routes we also import `keep-internet-working.yaml` (`.well-known`, favicon, `robots.txt`, root sitemap) and set **thresholds** for generic browsers. See `policies/dspace.yaml` for the full layout.

**Proxy note:** with `USE_REMOTE_ADDRESS=true`, Googlebot often needs `allow-googlebot-xff-fcrdns.yaml`; Better Stack uses User-Agent on `/` or `/home` because probe IP may not match `remote_addresses`.

## Example production analytics

The screenshot below is from a **Kibana** (ELK-style) dashboard for the DSpace host **`openaccess.uoc.edu`** (Universitat Oberta de Catalunya). It shows Anubis decision counts over time: **ALLOW** (largest share), **CHALLENGE**, and **DENY**, with summary cards for total requests, denials, and challenges. You can bundle the same PNG with the YAML pack when sharing with other institutions so they see how policies behave at repository scale.

![Stacked time series of Anubis ALLOW, CHALLENGE, and DENY for openaccess.uoc.edu](/share/dspace-6-7-anubis-routes/anubis-traffic-dashboard-openaccess-uoc.png)

The image file also lives in the share directory: [`anubis-traffic-dashboard-openaccess-uoc.png`](/share/dspace-6-7-anubis-routes/anubis-traffic-dashboard-openaccess-uoc.png).

## Share pack (YAML files)

From a checkout of this repository, the files live under:

`docs/static/share/dspace-6-7-anubis-routes/`

| File | Purpose |
|------|---------|
| [`dspace-routes-combined.yaml`](/share/dspace-6-7-anubis-routes/dspace-routes-combined.yaml) | **Single file** — import this once from your policy (easiest handoff). |
| [`dspace-static-allow.yaml`](/share/dspace-6-7-anubis-routes/dspace-static-allow.yaml) | Public static assets (themes, assets, bitstreams). |
| [`dspace-routes-d7-api.yaml`](/share/dspace-6-7-anubis-routes/dspace-routes-d7-api.yaml) | D7 API, protocols, path-`/browse`. |
| [`dspace-routes-d6-legacy.yaml`](/share/dspace-6-7-anubis-routes/dspace-routes-d6-legacy.yaml) | D6 legacy paths. |
| [`dspace-routes-aggregator.example.yaml`](/share/dspace-6-7-anubis-routes/dspace-routes-aggregator.example.yaml) | Template for fragment `import:` lines; replace `IMPORT_DIR` with an **absolute** directory path. |
| [`dspace-whitelist-custom-combined.yaml`](/share/dspace-6-7-anubis-routes/dspace-whitelist-custom-combined.yaml) | Single file for custom ALLOW rules (monitoring, Google extras, academic bots). |
| [`dspace-whitelist-aggregator.example.yaml`](/share/dspace-6-7-anubis-routes/dspace-whitelist-aggregator.example.yaml) | Example import order for the full ALLOW block. |
| [`better-stack-uptime-eu.yaml`](/share/dspace-6-7-anubis-routes/better-stack-uptime-eu.yaml), [`allow-google-search-ipv4.yaml`](/share/dspace-6-7-anubis-routes/allow-google-search-ipv4.yaml), [`allow-google-site-verification.yaml`](/share/dspace-6-7-anubis-routes/allow-google-site-verification.yaml), [`allow-googlebot-xff-fcrdns.yaml`](/share/dspace-6-7-anubis-routes/allow-googlebot-xff-fcrdns.yaml), [`academic-bots.yaml`](/share/dspace-6-7-anubis-routes/academic-bots.yaml), [`keep-internet-working.yaml`](/share/dspace-6-7-anubis-routes/keep-internet-working.yaml) | Individual whitelist fragments (English comments). |
| [`anubis-traffic-dashboard-openaccess-uoc.png`](/share/dspace-6-7-anubis-routes/anubis-traffic-dashboard-openaccess-uoc.png) | Example analytics screenshot (Kibana) for **openaccess.uoc.edu** — optional attachment for colleagues. |
| [`dspace-6-7-anubis-routes-handout.pdf`](/share/dspace-6-7-anubis-routes/dspace-6-7-anubis-routes-handout.pdf) | Printable handout (English). |
| [`dspace-6-7-anubis-routes-handout.md`](/share/dspace-6-7-anubis-routes/dspace-6-7-anubis-routes-handout.md) | Markdown source for the PDF (relative paths for offline zip). |
| [`EMAIL-DRAFT-EN.txt`](/share/dspace-6-7-anubis-routes/EMAIL-DRAFT-EN.txt) | Example covering email in English. |

If the links do not resolve in your viewer, open the files in the repository at `docs/static/share/dspace-6-7-anubis-routes/`.

## How to wire it into Anubis

1. Copy the share directory to a path on the server, e.g. `/etc/anubis/dspace-routes/`.
2. In your main policy file (the one referenced by `POLICY_FNAME`), under `bots:`, add DENY rules first, then whitelist, then DSpace routes.

**Whitelist + routes (recommended skeleton):**

```yaml
bots:
  # ... DENY imports ...
  - import: /etc/anubis/dspace-routes/dspace-whitelist-custom-combined.yaml
  - import: (data)/crawlers/_allow-good.yaml
  - import: /etc/anubis/dspace-routes/dspace-routes-combined.yaml
  - import: /etc/anubis/dspace-routes/keep-internet-working.yaml
  # ... generic-browser WEIGH + thresholds ...
```

**DSpace routes only (if you already have your own crawler ALLOW list):**

```yaml
bots:
  # ... your other imports and rules ...
  - import: /etc/anubis/dspace-routes/dspace-routes-combined.yaml
```

**Option B — three fragments + aggregator:**

- Copy `dspace-routes-aggregator.example.yaml` to e.g. `dspace-routes.yaml`.
- Replace every `IMPORT_DIR` with the absolute directory that holds the three fragment files (no trailing slash in the placeholder text; the example uses `IMPORT_DIR/dspace-…`).

```yaml
bots:
  - import: /etc/anubis/dspace-routes/dspace-routes.yaml
```

**Option C — fork of Anubis with embedded `(data)/` policies:**

- Copy the three fragments into `data/common/` next to `dspace-routes.yaml` and rebuild, **or** merge upstream when equivalent rules exist. Imports use the `(data)/common/…` prefix as documented in the main Anubis policy docs.

## Related configuration in this fork

See `policies/dspace.yaml` and `data/botPolicies.yaml` for DENY lists, `thresholds`, `store`, and `status_codes`. Keep whitelist YAML in sync with `data/services/`, `data/common/allow-google*.yaml`, and `data/crawlers/academic-bots.yaml` when you change production.

## Maintenance

When you update route or whitelist rules under `data/`, update the matching English files under `docs/static/share/dspace-6-7-anubis-routes/`.
