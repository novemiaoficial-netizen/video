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

## Paso a paso con una GPU alquilada en RunPod (si no tienes GPU propia)

1. Crea una cuenta en https://runpod.io y recarga unos 10 €.
2. Pulsa **Deploy / Pods**, elige una **RTX 4090** (24 GB) — o una **A100/H100 80 GB** para la calidad máxima — y la plantilla **RunPod PyTorch**. Pon al menos **100 GB** de disco (*Container/Volume Disk*).
3. Cuando arranque, pulsa **Connect → Web Terminal** (o Jupyter → Terminal) y pega:

```bash
git clone -b claude/ecstatic-maxwell-qzd86x https://github.com/novemiaoficial-netizen/video.git
cd video/Wan2.2
bash instalar.sh
```

(Si el repositorio es privado, GitHub te pedirá usuario y un *token* como contraseña.)

4. Genera tu vídeo:

```bash
bash generar.sh "A woman walks down a street in Madrid at sunset, golden light, handheld camera, realistic documentary style"
```

5. El vídeo aparece en `video/Wan2.2/videos/`. Descárgalo desde el explorador de archivos de Jupyter (clic derecho → Download).
6. **Apaga el Pod (Stop/Terminate) al terminar**: se cobra mientras esté encendido.

Con tu propio PC (Linux con NVIDIA de 24 GB o más) los pasos son los mismos desde el punto 3.

## Uso de los scripts

| Qué quieres | Comando |
|---|---|
| Instalar (una vez) | `bash instalar.sh` |
| Instalar modelos de máxima calidad (GPU 80 GB) | `bash instalar.sh grande` |
| Texto → vídeo | `bash generar.sh "descripción"` |
| Imagen → vídeo | `bash generar.sh "descripción" mifoto.jpg` |
| Máxima calidad | `CALIDAD=grande bash generar.sh "descripción" [foto.jpg]` |

Cada vídeo dura unos 5 s y tarda varios minutos en generarse (más en la RTX 4090 que en una H100).

## Uso manual (sin scripts)

```bash
pip install -r requirements.txt
huggingface-cli download Wan-AI/Wan2.2-TI2V-5B --local-dir ./Wan2.2-TI2V-5B
python generate.py --task ti2v-5B --size 1280*704 --ckpt_dir ./Wan2.2-TI2V-5B --offload_model True --convert_model_dtype --t5_cpu --prompt "Tu descripción"
```

## Consejos para que parezca real

- Describe **cámara, luz y estilo**: "plano medio, cámara en mano, luz natural, 35 mm, estilo documental".
- Una acción por clip (los clips duran ~5 s).
- Los prompts en inglés suelen dar mejor resultado.
- `--offload_model True --convert_model_dtype --t5_cpu` reducen el uso de memoria de la GPU.
- Opciones completas: `python generate.py --help` y el `README.md` original (en inglés).
