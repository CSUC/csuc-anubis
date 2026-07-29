# Polítiques Anubis per projecte

Cada fitxer YAML d'aquesta carpeta defineix un conjunt de regles (bots, thresholds,
configuració) optimitzat per a un tipus de projecte concret. L'objectiu és reutilitzar
la mateixa imatge d'Anubis per a qualsevol servei, seleccionant la política adequada
mitjançant la variable d'entorn `POLICY_FNAME`.

## Polítiques disponibles

| Fitxer | Projecte objectiu | Característiques principals |
|---|---|---|
| `dspace.yaml` | DSpace 6 + 7 (XMLUI/JSPUI + Angular + REST) | Rutes modulars: `dspace-routes-d7-api.yaml`, `dspace-routes-d6-legacy.yaml` (via `dspace-routes.yaml`) |
| `nextjs-generic.yaml` | Next.js / SPA genèric | ALLOW /_next/*, /api/*; sense regles específiques DSpace |

## Com funciona

1. El `Dockerfile` copia `policies/` a `/etc/anubis/policies/` dins la imatge.
2. Al `deployment.yaml`, cada contenidor Anubis rep la variable `POLICY_FNAME`
   amb la ruta del fitxer de política corresponent.
3. Si `ANUBIS_POLICY_FILE` **no s'especifica** (o és buit), Anubis usa la
   **política built-in** per defecte (la compilada dins el binari).
4. Cada projecte **tria explícitament** la seva política al `config.yaml`
   de l'entorn, a nivell d'instància.

## Exemple config.yaml

```yaml
instances:
  # Projecte DSpace → política específica DSpace
  upf:
    ANUBIS_POLICY_FILE: /etc/anubis/policies/dspace.yaml

  # Projecte Next.js → política específica Next.js
  prc:
    ANUBIS_POLICY_FILE: /etc/anubis/policies/nextjs-generic.yaml

  # Projecte sense política personalitzada → Anubis usa la built-in
  demo:
    HOST: demo.example.com
```

## Crear una política nova

1. Copiar `dspace.yaml` o `nextjs-generic.yaml` com a plantilla.
2. Ajustar les regles `bots:` (imports `(data)/` i regles inline).
3. Ajustar `thresholds:` segons la tolerància desitjada.
4. Desar el fitxer a `policies/<projecte>.yaml`.
5. Reconstruir la imatge Anubis (`docker build`).
6. Configurar `ANUBIS_POLICY_FILE` a la instància corresponent.

## Imports disponibles `(data)/`

Els imports `(data)/...` fan referència als fitxers compilats dins el binari
d'Anubis (carpeta `data/` del codi font). Alguns útils:

- `(data)/bots/_deny-pathological.yaml` — bots maliclosos
- `(data)/bots/seo-scrapers-aggressive.yaml` — SEO scrapers agressius
- `(data)/bots/deny-meta-facebook.yaml` — DENY IPs Meta/Facebook (AS32934); importar **abans** de `dspace-routes`
- `(data)/meta/ai-block-aggressive.yaml` — bloqueig total IA/LLM
- `(data)/meta/ai-block-moderate.yaml` — bloqueig moderat IA
- `(data)/crawlers/_allow-good.yaml` — cercadors legítims (Google, Bing...)
- `(data)/crawlers/academic-bots.yaml` — bots acadèmics
- `(data)/common/keep-internet-working.yaml` — .well-known, favicon, robots.txt
- `(data)/common/allow-google-site-verification.yaml` — fitxer HTML de verificació Google Search Console (`/google*.html`)
- `(data)/common/allow-googlebot-xff-fcrdns.yaml` — Googlebot quan la IP del rastrejador només és fiable a `X-Forwarded-For` (FCrDNS)
- `policies/dspace.yaml` — política DSpace 6+7; rutes via `- import: (data)/common/dspace-routes.yaml`
- `(data)/common/dspace-routes.yaml` — agregador (static → D7 API → D6 legacy → D7 UI challenge)
- `(data)/common/dspace-static-allow.yaml` — ALLOW `/themes/`, `/assets/`, etc. (inclòs a l'agregador)
- `(data)/common/dspace-routes-d7-api.yaml`, `dspace-routes-d6-legacy.yaml` — fragments (no cal duplicar-los a `policies/dspace.yaml`)

**Desplegament sense recompilar el binari:** els imports `(data)/` llegeixen el YAML **embutit** al compilar.
Per aplicar canvis nous a `data/common/` sense `go build`, importeu la ruta absoluta al disc
(p. ex. `- import: /rpb/src/anubis/data/common/dspace-static-allow.yaml`) **abans** dels imports `(data)/`.

## Better Stack Uptime

El fitxer `(data)/services/better-stack-uptime-eu.yaml` defineix un **`ALLOW`** per monitors
Better Stack amb una **expressió CEL** que exigeix alhora **portada** (`/` o `/home`) i el
**User-Agent** documentat a la FAQ oficial. Així, un UA falsificat només afecta la portada,
no `/server/api`, bitstreams, etc.

**Risc:** el User-Agent és falsificable; qui el copiï encara pot obtenir `ALLOW` sobre `/` o
`/home`. Si cal més garantia, useu una **cabçera secreta** al check de Better Stack i una regla
`headers_regex` (o torneu a `remote_addresses` quan `X-Real-Ip` sigui fiable).

### Alternativa per IP (`remote_addresses`)

Si en un entorn **`X-Real-Ip`** reflecteix el client real (p. ex. **`USE_REMOTE_ADDRESS=false`**
i cadena **`X-Forwarded-For`** coherent des del F5/Ingress), podeu tornar a una regla basada en
`remote_addresses` amb el JSON `https://uptime.betterstack.com/ips-by-cluster.json` (clau `"eu"`).
Amb **`USE_REMOTE_ADDRESS=true`**, el middleware `RemoteXRealIP` sol deixar `X-Real-Ip` en la IP
del darrer salt TCP i la allowlist per IP **no** coincideix amb el probe.

### Com verificar-ho als logs i mètriques

- Als logs estructurats, el context inclou **`check_result.rule`** i **`check_result`** amb acció
  `ALLOW` vs `CHALLENGE` (vegeu comentaris a `policies/dspace.yaml`).
- Amb `level: debug` hi ha més traça per petició (més volum).
- Endpoint **`/metrics`**: comptador `anubis_policy_results{action="ALLOW|CHALLENGE|...",rule="..."}`.

## Google Search Console i Googlebot darrere de proxy

- **Verificació per fitxer HTML**: el client `Google-Site-Verification/1.0` no resol challenges;
  la regla importada `allow-google-site-verification.yaml` fa **`ALLOW`** a `GET`/`HEAD` sobre
  `/google<token>.html` quan l’UA coincideix.
- **Indexació (Googlebot)**: la regla `googlebot.yaml` exigeix UA **i** que `X-Real-Ip` sigui dins
  els rangs oficials; amb `USE_REMOTE_ADDRESS=true` sovint falla. `allow-googlebot-xff-fcrdns.yaml`
  aplica **FCrDNS** sobre el **primer** valor de `X-Forwarded-For` (recomanat per Google per
  verificar Googlebot). Si XFF és buit o manipulat, la regla no concedeix `ALLOW`.

### Canvis recents (política)

- **2026-07-29**: ALLOW `/Shibboleth.sso/…` a `dspace-routes-d7-api.yaml` per no substituir el
  login SAML per HTML de challenge (DSpace 7 + mod_shib; incidència openaccess.uoc.edu).
- **2026-07-28**: Es retira `dspace7-home` (ALLOW `/`); la portada D6/D7 torna als umbrals.
  Es elimina el fragment D7 UI challenge (`/search` també als umbrals) per una sola cookie.
- **2026-07-28**: CHALLENGE de rutes D7 UI (`dspace-search`, browse community/collection) passa de
  difficulty **8** a **4** (alineat amb `DIFFICULTY` / `moderate-suspicion`).
- **2026-07-28**: `deny-meta-facebook.yaml` (DENY AS32934) importat a `dspace.yaml` abans de
  `dspace-routes`, després de l’incident UIC-pro (crawl `*.fbsv.net` via `/browse` ALLOW i UA Mozilla).
  Anubis no té rate-limit; el DENY per prefix és la mitigaó fiable sense tocar Googlebot/acadèmics.
- **2026-07-21**: Es retiren els CHALLENGE per ruta a D6 Discovery/JSPUI
  (`dspace-routes-d6-legacy.yaml`); aquestes URLs cauen als umbrals (`generic-browser`)
  per evitar un segon PoW (la cookie JWT queda lligada al hash de la regla).
- **2026-06-03** (històric): Rutes D6 XMLUI Discovery i JSPUI search van passar de ALLOW a
  **CHALLENGE** (fast, difficulty 8); revertit el 2026-07-21 a favor dels umbrals.
- **2026-04-20**: Imports `allow-google-site-verification.yaml` i `allow-googlebot-xff-fcrdns.yaml`
  a `dspace.yaml` i `data/botPolicies.yaml`.
- **2026-04-17**: Reordenat la importació de Better Stack com a primer `ALLOW` a `dspace.yaml`,
  `nextjs-generic.yaml` i `data/botPolicies.yaml`; documentació i fonts al servei `better-stack-uptime-eu.yaml`.
- **2026-04-17 (tarda)**: `better-stack-uptime-eu` passa a **ALLOW per User-Agent** (sense
  `remote_addresses`) per entorns on la IP client no arriba bé a Anubis.
