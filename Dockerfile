# Sin apt: en vuestro CI fallan las firmas (Debian y Ubuntu). Misma familia que rpb7-frontend (Alpine + apk).
FROM golang:1.26-alpine AS builder

RUN apk add --no-cache bash git nodejs npm

WORKDIR /build
COPY package.json package-lock.json ./
RUN npm ci --ignore-scripts

COPY . .
ENV PATH=/build/node_modules/.bin:$PATH

RUN mkdir -p web/static/locales && \
    cp lib/localization/locales/*.json web/static/locales/

RUN cd xess && postcss ./xess.css -o xess.min.css

RUN cd web && \
    for file in $(find js -name '*.ts' -o -name '*.mjs'); do \
      out="static/${file}"; \
      if echo "$file" | grep -q '\.ts$'; then \
        out="static/$(echo "$file" | sed 's/\.ts$/.mjs/')"; \
      fi; \
      mkdir -p "$(dirname "$out")"; \
      esbuild "$file" --sourcemap --bundle --minify --outfile="$out"; \
    done

RUN go generate ./...

ARG VERSION=1.26.2-csuc
ENV CGO_ENABLED=0
RUN go build -o /anubis -ldflags "-s -w -X 'github.com/TecharoHQ/anubis.Version=${VERSION}'" ./cmd/anubis

FROM alpine:3.21
RUN apk add --no-cache ca-certificates
COPY --from=builder /anubis /usr/local/bin/anubis
# Polítiques per projecte: cada Deployment tria la seva via POLICY_FNAME
COPY policies/ /etc/anubis/policies/
ENTRYPOINT ["/usr/local/bin/anubis"]
