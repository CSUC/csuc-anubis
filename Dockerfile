FROM golang:1.24-bookworm AS builder

# Actualizar el llavero de Debian antes de apt: en CI a veces falla apt-get update con NO_PUBKEY
# porque la imagen base trae debian-archive-keyring antiguo respecto a los mirrors.
RUN set -eux; \
    curl -fsSL -o /tmp/debian-archive-keyring.deb \
      "http://deb.debian.org/debian/pool/main/d/debian-archive-keyring/debian-archive-keyring_2023.3+deb12u2_all.deb"; \
    dpkg -i /tmp/debian-archive-keyring.deb; \
    rm -f /tmp/debian-archive-keyring.deb

RUN apt-get update && apt-get install -y brotli zstd nodejs npm && rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY . .

RUN npm ci --ignore-scripts
ENV PATH="/build/node_modules/.bin:${PATH}"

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

ARG VERSION=1.25.0-csuc
RUN go build -o /anubis -ldflags "-s -w -X 'github.com/TecharoHQ/anubis.Version=${VERSION}'" ./cmd/anubis

FROM debian:bookworm-slim
# bookworm-slim no trae curl; ADD descarga el .deb sin usar apt.
ADD http://deb.debian.org/debian/pool/main/d/debian-archive-keyring/debian-archive-keyring_2023.3+deb12u2_all.deb /tmp/debian-archive-keyring.deb
RUN dpkg -i /tmp/debian-archive-keyring.deb && rm -f /tmp/debian-archive-keyring.deb \
    && apt-get update && apt-get install -y --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/*
COPY --from=builder /anubis /usr/local/bin/anubis
ENTRYPOINT ["anubis"]
