WorldCupProject
===============

Este proyecto analiza partidos del Mundial y compara modelos de regresión para predecir goles visitantes.

Archivos principales
- `worldcup_analysis.py`: script principal. Carga `data/WorldCupMatches.csv`, entrena 3 modelos, guarda métricas y genera un reporte en `plots/report.html`.
- `data/WorldCupMatches.csv`: dataset con columnas (ej.: `equipo_a`, `equipo_b`, `goles_equipo_a`, `goles_equipo_b`, `goleadores_equipo_a`, `goleadores_equipo_b`, `fecha_partido`, `fase`).
- `plots/`: carpeta donde se guardan gráficos, CSVs de resumen y `report.html`.

Requisitos

Instala las dependencias (recomendado usar un virtualenv):

```powershell
python -m pip install -r requirements.txt
```

Uso

Ejecuta el análisis y genera el informe:

```powershell
$env:MPLBACKEND='Agg'; python worldcup_analysis.py
```

Opciones
- `--models "Regresión Lineal,Random Forest"` — ejecutar/mostrar sólo modelos seleccionados.

Salida
- `plots/model_comparison.csv`
- `plots/team_summary.csv`
- `plots/player_summary.csv`
- `plots/report.html`

Siguientes mejoras
- Normalizar nombres de jugadores, combinar variantes.
- Añadir métricas adicionales (asistencias, minutos).
- Mejorar diseño del HTML con CSS.
