# **README.md - Sistema de Detección de Fatiga para Conductores**

## 📋 Descripción del Proyecto

Sistema de visión por computadora que detecta fatiga en conductores mediante el análisis de la apertura ocular en tiempo real. Utiliza la cámara web para monitorizar los ojos del usuario y activa una alerta visual y sonora cuando detecta que los ojos permanecen cerrados por más de 3 segundos.

## 🚀 Características Principales

- **Detección facial en tiempo real** usando MediaPipe Face Mesh
- **Cálculo del Eye Aspect Ratio (EAR)** para determinar apertura ocular
- **Sistema de alertas** visual y sonoro
- **Interfaz intuitiva** con información en tiempo real
- **Sistema de calibración automática** del umbral EAR
- **Estadísticas de uso** y porcentaje de fatiga detectada

## 🛠️ Tecnologías Utilizadas

- **Python 3.12+**
- **OpenCV** - Procesamiento de video y visión por computadora
- **MediaPipe** - Detección de landmarks faciales
- **PyGame** - Sistema de sonidos y alertas
- **NumPy** - Cálculos matemáticos y procesamiento de arrays

## 📁 Estructura del Proyecto

```
fatigue-detector/
│
├── fatigue_detector.py    # Código principal del sistema
├── create_alert_sound.py  # Generador del sonido de alerta
├── alert.wav             # Archivo de sonido de alerta
└── README.md             # Este archivo
```

## ⚙️ Configuración del Entorno

### Prerrequisitos
- Python 3.12 o superior
- Cámara web funcionando
- Sistema operativo: Windows, macOS o Linux

### Instalación

1. **Clonar o descargar los archivos del proyecto**

2. **Instalar dependencias:**
```bash
pip install opencv-python mediapipe numpy pygame
```

## 🎮 Ejecución del Sistema

### Paso 1: Generar el sonido de alerta (opcional)
```bash
python create_alert_sound.py
```
*Nota: Si el archivo `alert.wav` ya existe, puedes saltar este paso.*

### Paso 2: Ejecutar el sistema principal
```bash
python fatigue_detector.py
```

## 🎯 Controles de la Aplicación

- **`q`** - Salir de la aplicación
- **`r`** - Recalibrar automáticamente el umbral EAR
- **Cerrar ventana** - Alternativa para salir

## 📊 Interpretación de la Interfaz

La ventana muestra en tiempo real:
- **Contornos verdes** alrededor de los ojos detectados
- **Valores EAR** para cada ojo (Eye Aspect Ratio)
- **Estado actual**: "OJOS ABIERTOS" (verde) o "OJOS CERRADOS" (rojo)
- **EAR promedio** y tiempo con ojos cerrados
- **Barra de progreso** que indica el avance hacia la alerta
- **Estadísticas** de porcentaje de tiempo con ojos cerrados

## ⚡ Parámetros Ajustables

En el código `fatigue_detector.py` puedes modificar:

- `alert_threshold = 3.0` - Tiempo en segundos para activar alerta
- `ear_threshold = 0.25` - Umbral EAR para considerar ojo cerrado
- `alert_cooldown = 5` - Tiempo mínimo entre alertas consecutivas

## 🎵 Personalización del Sonido

Para cambiar el sonido de alerta:
1. Reemplazar el archivo `alert.wav`
2. Asegurarse de que esté en el mismo directorio
3. El sistema cargará automáticamente el nuevo sonido

## 🐛 Solución de Problemas

### Error: "No se pudo acceder a la cámara"
- Verificar que la cámara no esté siendo usada por otra aplicación
- Comprobar permisos de la cámara en el sistema operativo

### Error: "No se pudo cargar alert.wav"
- El sistema funcionará con un tono por defecto
- Ejecutar `python create_alert_sound.py` para regenerar el archivo

### Detección imprecisa
- Usar buena iluminación frontal
- Presionar `r` para recalibrar el umbral EAR
- Ajustar `ear_threshold` en el código si es necesario

## 📈 Métricas del Sistema

Al cerrar la aplicación se muestran estadísticas:
- Total de frames procesados
- Frames con ojos cerrados detectados
- Porcentaje de tiempo con fatiga detectada

## 🔒 Consideraciones de Privacidad

- El procesamiento se realiza localmente
- No se almacenan imágenes ni videos
- Solo se conservan métricas agregadas anónimas

---

**🎓 Proyecto académico de Computación Gráfica - Detección de Fatiga en Conductores**
