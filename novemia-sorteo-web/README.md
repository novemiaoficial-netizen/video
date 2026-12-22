# NOVEM IA: sorteo de una web gratis (vertical, 20 s)

Vídeo final: `novemia-sorteo-web-gratis.mp4` (1080x1920, 30 fps).

Para regenerarlo, desde `src/`:

    npm i three cannon-es esbuild playwright
    npx esbuild main.js --bundle --format=esm --outfile=b.js
    node r.cjs full        # fotogramas en fr/
    python3 a.py           # música y efectos (a.wav)
    python3 mix.py         # añade la voz (mix.wav)
    ffmpeg -framerate 30 -i fr/%04d.jpg -i mix.wav -pix_fmt yuv420p -crf 16 -af loudnorm=I=-14:TP=-1.5 -t 20 out.mp4

Textos en `index.html`; tiempos en `main.js`.

## Versión 2 (profesional, 44 s)

`v2/novemia-webs-profesionales-sorteo.mp4`. Mismos pasos desde `v2/src/`, ejecutando antes `node shots.cjs`
(captura las webs de ejemplo de `sites.html`) y usando `-t 44`. Las webs son ejemplos de diseño, no clientes reales. Fotos de Unsplash.
