#!/usr/bin/env bash
# Genera un vídeo con Wan 2.2.
# Uso:
#   bash generar.sh "descripción del vídeo"                    -> texto a vídeo
#   bash generar.sh "descripción del vídeo" foto.jpg           -> imagen a vídeo
#   CALIDAD=grande bash generar.sh "descripción" [foto.jpg]    -> modelos A14B (GPU de 80 GB)
# El vídeo se guarda en la carpeta videos/
set -e
cd "$(dirname "$0")"

PROMPT="$1"
IMAGEN="$2"
if [ -z "$PROMPT" ]; then
  echo 'Uso: bash generar.sh "descripción del vídeo" [imagen.jpg]'
  exit 1
fi
if [ -n "$IMAGEN" ] && [ ! -f "$IMAGEN" ]; then
  echo "ERROR: no encuentro la imagen $IMAGEN"
  exit 1
fi

mkdir -p videos
SALIDA="videos/wan_$(date +%Y%m%d_%H%M%S).mp4"

if [ "$CALIDAD" = "grande" ]; then
  if [ -n "$IMAGEN" ]; then
    python generate.py --task i2v-A14B --size 1280*720 --ckpt_dir ./Wan2.2-I2V-A14B \
      --offload_model True --convert_model_dtype --image "$IMAGEN" --prompt "$PROMPT" --save_file "$SALIDA"
  else
    python generate.py --task t2v-A14B --size 1280*720 --ckpt_dir ./Wan2.2-T2V-A14B \
      --offload_model True --convert_model_dtype --prompt "$PROMPT" --save_file "$SALIDA"
  fi
else
  EXTRA=()
  [ -n "$IMAGEN" ] && EXTRA=(--image "$IMAGEN")
  python generate.py --task ti2v-5B --size 1280*704 --ckpt_dir ./Wan2.2-TI2V-5B \
    --offload_model True --convert_model_dtype --t5_cpu "${EXTRA[@]}" --prompt "$PROMPT" --save_file "$SALIDA"
fi

echo "Vídeo guardado en: $SALIDA"
