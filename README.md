<p align="center">
 <img src="assets/cat/cat_icon.png" alt="Bananocat" width="160">
</p>

<h1 align="center">Bananocat</h1>

<p align="center">
  Una mascota digital que vive en tu escritorio de Windows.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/PySide6-Qt6-41CD52?logo=qt&logoColor=white" alt="PySide6">
  <img src="https://img.shields.io/badge/Plataforma-Windows-0078D6" alt="Windows">
</p>

## Descargar

1. Entra a [Releases](https://github.com/jzzzph/desktop-bananocat/releases) y descarga `Bananocat-windows.zip` de la última versión.
2. Descomprime el ZIP (clic derecho → **Extraer todo**).
3. Abre la carpeta `Bananocat` y haz doble clic en **`Bananocat.exe`**.

No necesitas instalar Python ni nada más.

> **¿Windows dice "Windows protegió su PC"?** Es normal con programas nuevos que no
> están firmados digitalmente (la firma cuesta dinero y se usa en software comercial).
> Haz clic en **Más información → Ejecutar de todas formas**. El código completo está
> en este repositorio por si quieres revisarlo.

## Sobre el proyecto

Bananocat es un pequeño gato en pixel art que vive en tu escritorio de Windows.
Flota encima de tus ventanas, sin fondo ni bordes, y te acompaña mientras
trabajas o estudias: camina por la barra de tareas, se toma sus descansos y de vez
en cuando te deja un mensaje corto, como recordarte tomar agua o que ya es tarde.
Puedes hacerle clic, agarrarlo con el mouse y soltarlo para verlo caer. La idea es
que con el tiempo tenga su propio sistema de comportamiento.

### ¿Por qué este proyecto?

Lo estoy desarrollando para aprender Python y programación de interfaces
gráficas con Qt (PySide6) construyendo algo real, no solo ejercicios sueltos.

En lugar de copiar código terminado, lo construyo paso a paso y por versiones,
entendiendo cada parte antes de avanzar: cómo funciona una ventana, cómo se
dibujan los sprites, cómo se calculan las coordenadas y cómo responde el
programa a los eventos del mouse. Cada versión agrega una sola función nueva
y queda guardada con su propio tag en Git, así que el historial del repositorio
muestra cómo fue creciendo el proyecto.

### Arte

Todos los sprites están dibujados por mí en [Pixelorama](https://pixelorama.org).

La fuente es [Pixelify Sans](https://github.com/eifetx/Pixelify-Sans), con licencia
SIL Open Font License (incluida en `assets/fonts/OFL.txt`).

## Estructura del proyecto

```
desktop-bananocat/
├── assets/
│   ├── cat/
│   │   ├── idle.png          # sprite sheet de la animación idle (6 frames)
│   │   ├── sprint.png        # sprite sheet de la animación de correr (4 frames)
│   │   ├── cat_icon.png      # ícono de la bandeja del sistema
│   │   └── cat_icon.ico      # ícono del ejecutable
│   └── fonts/                # fuente pixel art y su licencia
├── design/
│   ├── v1/                   # primer diseño del bananocat
│   ├── v2/                   # rediseño actual
│   └── DESIGN_LOG.md         # historial de diseño
├── desktop_cat/
│   ├── __init__.py
│   ├── animation.py          # sprite sheets, espejo, escala y clase Animation
│   ├── cat.py                # el "cerebro": decide qué hace y qué dice el gato
│   ├── error_log.py          # registro de errores en un archivo
│   ├── paths.py              # rutas centralizadas del proyecto
│   ├── pet_window.py         # el "cuerpo": dibuja, mueve y recibe el mouse
│   ├── phrases.py            # frases del gato según la hora y lo que hace
│   ├── speech_bubble.py      # burbuja de diálogo que sigue al gato
│   ├── settings.py           # ajustes guardados entre ejecuciones
│   ├── settings_window.py    # ventana de ajustes
│   ├── single_instance.py    # evita que se abran dos gatos
│   ├── style.py              # fuente y colores de toda la app
│   └── tray.py               # ícono y menú de la bandeja del sistema
├── bananocat.spec            # receta de PyInstaller para generar el .exe
├── version_info.txt          # nombre y versión que muestra el .exe
├── build.bat                 # genera el ejecutable y el ZIP
├── main.py
└── requirements.txt
```

Cada módulo tiene una sola responsabilidad. La idea principal del diseño es
**"la ventana dibuja, el gato decide"**: la ventana solo sabe mostrar una imagen
en una posición, y la lógica del gato (estados, movimiento, comportamiento)
vivirá en módulos separados a medida que el proyecto crezca.

## Conceptos aplicados

**v0.1**
- Event loop y programación orientada a eventos
- Herencia de widgets de Qt y sobrescritura de métodos
- Ventanas sin bordes, siempre encima y ocultas de la barra de tareas (window flags)
- Transparencia por píxel y canal alfa en imágenes PNG
- Sistema de coordenadas de pantalla y área disponible del monitor
- Rutas independientes del directorio de trabajo con `pathlib`
- Señales y slots de Qt
- Referencias y recolector de basura en Python
- Organización del código en paquetes y módulos
- Entornos virtuales y control de versiones con Git (tags por versión)

**v0.2**
- Sprite sheets y recorte de frames usando coordenadas
- Animación con `QTimer` sin bloquear el event loop
- Ciclos de animación con el operador módulo
- Depuración con hipótesis y mediciones (`time.perf_counter`)
- Fuente única de verdad para el estado de la animación
- Separación entre lógica y presentación (clase `Animation`, duck typing)
- Archivos fuente (`.pxo`) vs. assets exportados

**v0.3 y v0.4**
- Dos relojes independientes: uno para la animación y otro para el movimiento
- Dirección como número (`1` / `-1`) y espejado de sprites con `QTransform`
- Límites de pantalla y *clamp* de valores
- Estados del gato (idle / correr) con duraciones aleatorias
- Punto de anclaje para cambiar de sprite sin que el gato "salte"
- Ramas en Git para prototipos y merge a `main`

**v0.5**
- Mensajes basados en reglas: frases según la hora del día y el estado del gato
- Una segunda ventana (la burbuja) que sigue al gato con `moveEvent`
- Fuentes personalizadas con `QFontDatabase` y estilos con QSS (el CSS de Qt)
- Ventana de ajustes sin bordes con barra de título propia
- Comunicación entre ventanas con señales propias (`Signal`)
- Ajustes persistentes con `QSettings`
- Escalado de pixel art manteniendo la nitidez
- Empaquetado con PyInstaller en modo carpeta, con ícono y datos de versión

**v0.6**
- Separación entre "cerebro" (`Cat`, decide) y "cuerpo" (`PetWindow`, dibuja y mueve)
- Eventos del mouse: distinguir un clic de un arrastre
- Coordenadas globales vs. locales al arrastrar una ventana
- Caída con gravedad (la velocidad aumenta en cada actualización)
- Una sola instancia con `QLocalServer` / `QLocalSocket`
- Registro de errores con `logging` y `sys.excepthook`
- Soporte básico para varios monitores

## Instalación

```bash
git clone https://github.com/jzzzph/desktop-bananocat.git
cd desktop-bananocat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Uso

```bash
python main.py
```

Con el gato:

- **Clic**: te responde algo.
- **Arrastrarlo**: lo levantas y, al soltarlo, cae de vuelta a la barra de tareas.

Desde el ícono del gato en la bandeja del sistema (junto al reloj):

- **Clic izquierdo** o clic derecho → **Ajustes**: cambia el tamaño, activa o desactiva los mensajes,
  hazlo quedarse quieto o pídele que diga algo. Los ajustes se recuerdan al volver a abrirlo.
- Clic derecho → **Salir**: cierra el programa.

Si el programa falla, los detalles quedan en
`C:\Users\<tu usuario>\AppData\Local\Bananocat\bananocat.log`.

## Generar el ejecutable

Con el entorno virtual creado, ejecuta:

```bash
.\build.bat
```

Se genera `dist\Bananocat\` (la carpeta con `Bananocat.exe`) y `dist\Bananocat-windows.zip`,
que es el archivo que se sube a GitHub Releases.

## Roadmap

- [x] v0.1: gato estático en el escritorio
- [x] v0.2: animación idle
- [x] v0.3: caminar
- [x] v0.4: movimiento por el escritorio
- [x] v0.5: mensajes, fuente pixel art y ventana de ajustes
- [x] v0.6: interacción con el mouse
- [ ] v0.7: sistema de comportamiento propio