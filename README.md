# AeroTrazo

La pizarra que se dibuja en el aire: la webcam sigue la mano y la punta del índice funciona
como un lápiz.


## Diagrama de la arquitectura

```mermaid
flowchart TD
    CAM["Camera<br/>OpenCV VideoCapture"] --> TRK["HandTracker<br/>MediaPipe: 21 puntos por mano"]
    TRK --> SMO["Suavizado<br/>filtro de la posición"]
    SMO --> GES["GestureRecognizer<br/>clasifica el gesto"]
 
    GES --> SM["AppState<br/>máquina de estados / modo actual"]
    SM --> TB["Toolbar<br/>barra de herramientas"]
    SM --> AREA["DrawingArea<br/>rectángulo de dos manos"]
    SM --> TOOLS["Herramientas<br/>Dibujar · Borrar · Seleccionar"]
 
    TB -->|color, grosor, herramienta| SM
    AREA -->|límites de dibujo| TOOLS
    TOOLS --> DOC["Document<br/>lista de Stroke"]
    TOOLS --> XF["Transformaciones<br/>escala · rotación · traslación"]
    XF --> DOC
 
    DOC --> REN["Renderer<br/>lienzo NumPy + mezcla con vídeo"]
    TB --> REN
    AREA --> REN
    CAM --> REN
    REN --> WIN["Ventana OpenCV<br/>imshow"]
    WIN -->|teclas| SM
```
## Instalación

Necesitas [Miniconda](https://docs.conda.io/en/latest/miniconda.html), Git y una webcam. Los
comandos son los mismos en Windows (desde **Anaconda Prompt**) y en Linux.

1. Clona el repositorio:

   ```bash
   git clone https://github.com/texem4k/aerotrazo.git
   cd aerotrazo
   ```

2. Crea el entorno y actívalo:

   ```bash
   conda env create -f environment.yml
   conda activate aerotrazo
   ```

3. Descarga el modelo de detección de manos (unos 8 MB, no se guarda en git):

   ```bash
   python -c "from urllib.request import urlretrieve; from aerotrazo import config; urlretrieve(config.HANDMODEL_URL, config.HANDMODEL_PATH)"
   ```

4. Comprueba la instalación:

   ```bash
   pytest
   python scripts/hand_tracker.py
   ```

   El segundo comando abre la cámara y dibuja el esqueleto de la mano. Se cierra con `q`.

Activa el entorno con `conda activate aerotrazo` en cada terminal nueva.

### Actualizar el entorno

Cuando cambie `environment.yml`:

```bash
conda env update -f environment.yml --prune
```

### Si algo falla

- **La cámara no abre en Windows:** permite el acceso en *Configuración → Privacidad → Cámara*.
- **La cámara no abre en Linux:** añade tu usuario al grupo `video` con
  `sudo usermod -aG video $USER` y vuelve a iniciar sesión.
- **OpenCV no encuentra librerías gráficas (Debian/Ubuntu):**
  `sudo apt install libgl1 libglib2.0-0`.

## Desarrollo

Antes de subir cambios, con el entorno activo:

```bash
ruff check --fix
ruff format
pytest
```

GitHub Actions repite estas comprobaciones en cada push a `main`, y los tests también en Windows.
