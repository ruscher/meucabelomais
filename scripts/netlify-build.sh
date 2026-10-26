#!/bin/sh
# Build na Netlify: a imagem de build traz ImageMagick 6 (convert/identify), sem o binário `magick`
# do ImageMagick 7 que os scripts usam. Quando ele falta, um shim traduz as duas formas usadas.
set -e
if ! command -v magick >/dev/null 2>&1; then
  shim="$(pwd)/.netlify-bin"
  mkdir -p "$shim"
  cat > "$shim/magick" <<'SHIM'
#!/bin/sh
if [ "$1" = "identify" ]; then shift; exec identify "$@"; fi
exec convert "$@"
SHIM
  chmod +x "$shim/magick"
  PATH="$shim:$PATH"
  export PATH
fi
npm run build
