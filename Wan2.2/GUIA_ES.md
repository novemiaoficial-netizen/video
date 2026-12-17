# Wan 2.2 — Guía rápida (español)

Código fuente de **Wan 2.2** (Alibaba / Wan-AI, licencia Apache 2.0, ver `LICENSE.txt`) para generar vídeos realistas con IA en tu propio ordenador o servidor con GPU.

> Este repositorio guarda solo el **código**. Los **pesos del modelo** (decenas de GB) se descargan aparte, y para generar hace falta una **GPU NVIDIA**.

## Qué modelo elegir

| Tarea | Modelo | Qué hace | GPU mínima orientativa |
|---|---|---|---|
| `ti2v-5B` | Wan2.2-TI2V-5B | Texto → vídeo o imagen → vídeo, 720p 24 fps | **24 GB** (RTX 4090) — la opción recomendada para empezar |
| `t2v-A14B` | Wan2.2-T2V-A14B | Texto → vídeo, máxima calidad | 80 GB (A100/H100) o varias GPU |
| `i2v-A14B` | Wan2.2-I2V-A14B | Imagen → vídeo, máxima calidad | 80 GB o varias GPU |
| `s2v-14B` | Wan2.2-S2V-14B | Imagen + audio → persona hablando/cantando | 80 GB |
| `animate-14B` | Wan2.2-Animate-14B | Animar / sustituir un personaje con un vídeo de referencia | 80 GB |

¿Sin GPU? Puedes alquilar una por horas (RunPod, Vast.ai, Lambda, Google Colab Pro, etc.).

## 1. Instalar

```bash
cd Wan2.2
pip install -r requirements.txt
# si flash_attn falla al compilar:
pip install flash-attn --no-build-isolation
```

Requisitos: Python 3.10+, PyTorch ≥ 2.4 con CUDA.

## 2. Descargar los pesos

```bash
pip install "huggingface_hub[cli]"
huggingface-cli download Wan-AI/Wan2.2-TI2V-5B --local-dir ./Wan2.2-TI2V-5B
```

(Cambia `TI2V-5B` por `T2V-A14B`, `I2V-A14B`, `S2V-14B` o `Animate-14B` según el modelo.)

## 3. Generar un vídeo

**Texto → vídeo (5B, una GPU de 24 GB):**

```bash
python generate.py --task ti2v-5B --size 1280*704 --ckpt_dir ./Wan2.2-TI2V-5B --offload_model True --convert_model_dtype --t5_cpu --prompt "Plano cinematográfico de una mujer caminando por una calle de Madrid al atardecer, luz dorada, cámara en mano, estilo documental realista"
```

**Imagen → vídeo (5B):**

```bash
python generate.py --task ti2v-5B --size 1280*704 --ckpt_dir ./Wan2.2-TI2V-5B --offload_model True --convert_model_dtype --t5_cpu --image examples/i2v_input.JPG --prompt "El gato mira a cámara mientras la brisa del mar mueve su pelo"
```

**Texto → vídeo, máxima calidad (A14B):**

```bash
python generate.py --task t2v-A14B --size 1280*720 --ckpt_dir ./Wan2.2-T2V-A14B --offload_model True --convert_model_dtype --prompt "Tu descripción aquí"
```

El vídeo `.mp4` se guarda en la carpeta actual.

## Consejos para que parezca real

- Describe **cámara, luz y estilo**: "plano medio, cámara en mano, luz natural, 35 mm, estilo documental".
- Una acción por clip (los clips duran ~5 s).
- Los prompts en inglés suelen dar mejor resultado.
- `--offload_model True --convert_model_dtype --t5_cpu` reducen el uso de memoria de la GPU.
- Opciones completas: `python generate.py --help` y el `README.md` original (en inglés).
