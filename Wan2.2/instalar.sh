#!/usr/bin/env bash
# Instala Wan 2.2 y descarga el modelo. Se ejecuta UNA sola vez.
# Uso:  bash instalar.sh            -> modelo 5B (GPU de 24 GB o más)
#       bash instalar.sh grande     -> modelos A14B de máxima calidad (GPU de 80 GB)
set -e
cd "$(dirname "$0")"

echo "== 1/4 Comprobando la GPU =="
if ! command -v nvidia-smi >/dev/null; then
  echo "ERROR: no se encuentra una GPU NVIDIA. Wan 2.2 necesita una (24 GB o más)."
  exit 1
fi
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader

echo "== 2/4 Instalando dependencias =="
python -m pip install --upgrade pip setuptools wheel
grep -v '^flash_attn' requirements.txt > /tmp/wan_requirements.txt
python -m pip install -r /tmp/wan_requirements.txt
python -m pip install "huggingface_hub[cli]"
# flash-attn acelera la generación, pero es opcional: si no compila, se sigue sin él.
python -m pip install flash-attn --no-build-isolation \
  || echo "AVISO: flash-attn no se pudo instalar; Wan funcionará igual, algo más lento."

echo "== 3/4 Descargando el modelo (puede tardar bastante) =="
if [ "$1" = "grande" ]; then
  huggingface-cli download Wan-AI/Wan2.2-T2V-A14B --local-dir ./Wan2.2-T2V-A14B
  huggingface-cli download Wan-AI/Wan2.2-I2V-A14B --local-dir ./Wan2.2-I2V-A14B
else
  huggingface-cli download Wan-AI/Wan2.2-TI2V-5B --local-dir ./Wan2.2-TI2V-5B
fi

mkdir -p videos
echo "== 4/4 Listo =="
echo 'Ahora genera un vídeo con:  bash generar.sh "tu descripción"'
