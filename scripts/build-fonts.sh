#!/usr/bin/env bash
# Gera WOFF2 com subconjunto latino (pt-BR + pontuação tipográfica) das fontes OFL do projeto.
# Requer: python3 com fontTools e brotli. Saída versionada em public/fonts/.
set -euo pipefail
out=public/fonts; mkdir -p "$out"
unicodes="U+0000-00FF,U+0131,U+0152-0153,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2190-2193,U+2212"
sub() { pyftsubset "$1" --output-file="$out/$2" --flavor=woff2 --unicodes="$unicodes" --layout-features='kern,liga,lnum,onum,ss01' --no-hinting --desubroutinize; }
sub "material/Bodoni_Moda,GFS_Didot/Bodoni_Moda/BodoniModa-VariableFont_opsz,wght.ttf" bodoni-moda.woff2
sub "material/Bodoni_Moda,GFS_Didot/Bodoni_Moda/BodoniModa-Italic-VariableFont_opsz,wght.ttf" bodoni-moda-italic.woff2
sub material/Lato/Lato-Light.ttf lato-300.woff2
sub material/Lato/Lato-Regular.ttf lato-400.woff2
sub material/Lato/Lato-Bold.ttf lato-700.woff2
cp "material/Bodoni_Moda,GFS_Didot/Bodoni_Moda/OFL.txt" "$out/OFL-Bodoni-Moda.txt"
cp material/Lato/OFL.txt "$out/OFL-Lato.txt"
ls -la "$out"
