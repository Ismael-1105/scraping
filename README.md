# EtherLab Scrape - Analizador de Empleos en LinkedIn

**Extracción inteligente de empleos y análisis de compatibilidad para desarrolladores.** Pega cualquier URL de búsqueda de empleos en LinkedIn y obtén una puntuación de compatibilidad inteligente basada en tu perfil profesional.

## 🎯 ¿Qué Hace?

- **Extrae** listados de empleos de los resultados de búsqueda de LinkedIn
- **Analiza** compatibilidad con tu perfil usando puntuación inteligente
- **Clasifica** empleos por calidad de coincidencia (70+ = Excelente, 40-69 = Considerar, <40 = Saltar)
- **Filtra** por habilidades, palabras clave, nivel de experiencia y preferencias remotas
- **Muestra** razonamientos detallados para cada puntuación

## ⚡ Inicio Rápido (5 Minutos)

### Requisitos Previos
- Python 3.10+
- Node.js 18+
- Credenciales de cuenta LinkedIn

### Configuración y Ejecución

```bash
# Navega al proyecto
cd scrape

# Configuración del backend
cd backend
pip install -r requirements.txt
playwright install
cp .env.example .env
# Edita .env con tus credenciales de LinkedIn

# Terminal 1: Inicia el backend
python main.py
# Deberías ver: "Application startup complete"

# Terminal 2: Inicia el frontend
cd frontend
npm install
npm run dev
# Deberías ver: "Local: http://localhost:5173"

# Abre http://localhost:5173 en el navegador
```

## 📁 Estructura del Proyecto

```
scrape/
├── backend/
│   ├── main.py              # Endpoints de FastAPI
│   ├── scraper.py           # Lógica de extracción y análisis
│   ├── requirements.txt
│   ├── .env.example         # Plantilla de configuración
│   └── .env                 # Tus credenciales (desde .env.example)
│
└── frontend/
    ├── src/
    │   ├── components/      # Componentes React (HeroPanel, ScrapeControlPanel, ScrapeResultsPanel)
    │   ├── types/           # Tipos de TypeScript
    │   ├── utils/           # Funciones auxiliares
    │   ├── App.tsx          # Componente principal
    │   ├── App.css          # Estilos profesionales
    │   └── index.css        # Sistema de diseño
    ├── package.json
    └── vite.config.ts
```

## 🔧 Configuración

### Backend `.env` (Requerido)
```env
# Credenciales de LinkedIn
LINKEDIN_EMAIL=tu_email@ejemplo.com
LINKEDIN_PASSWORD=tu_contraseña
LINKEDIN_BASE_URL=https://www.linkedin.com
LINKEDIN_PROFILE_URL=https://www.linkedin.com/in/tuperfil/

# Tu Perfil (mejora la coincidencia de empleos)
PROFILE_TARGET_ROLE=Ingeniero Backend
PROFILE_TARGET_SENIORITY=nivel-medio
PROFILE_YEARS_EXPERIENCE=5
PROFILE_REMOTE_PREFERENCE=remoto
PROFILE_REQUIRED_SKILLS=python,fastapi,sql,docker
PROFILE_PREFERRED_SKILLS=aws,kubernetes,graphql
PROFILE_EXCLUDED_TERMS=legacy,cobol
PROFILE_PREFERRED_LOCATIONS=remoto,san francisco
PROFILE_LANGUAGES=ingles,espanol

# Configuración de Extracción
LINKEDIN_BLOCK_SIZE=100
PLAYWRIGHT_DEFAULT_TIMEOUT_MS=8000
PLAYWRIGHT_NAV_TIMEOUT_MS=15000
PLAYWRIGHT_NETWORKIDLE_TIMEOUT_MS=2500
PLAYWRIGHT_BLOCK_HEAVY_ASSETS=true
```

### Frontend (Opcional)
```env
# Sobrescribe el endpoint de la API (por defecto: http://localhost:8000)
VITE_API_BASE_URL=http://localhost:8000
```

## 🚀 Uso

1. **Ingresa URL de LinkedIn** - Pega una URL de búsqueda de empleos
   ```
   https://www.linkedin.com/jobs/search/?keywords=python
   https://www.linkedin.com/jobs/search/?keywords=react&location=remote
   ```

2. **Configura Filtros** (Opcional)
   - Rol Objetivo: p. ej., "Ingeniero Backend Senior"
   - Habilidades Requeridas: Separadas por comas (p. ej., "python,fastapi")
   - Excluir Palabras Clave: Habilidades a evitar
   - Modo de Trabajo: Remoto/Presencial/Cualquiera

3. **Elige Modo de Extracción**
   - **Estático** (🟢 Rápido): Análisis de HTML, 2-5 segundos
   - **Dinámico** (⚙️ Más Lento): Automatización de navegador, 8-15 segundos

4. **Analiza** - Haz clic en "Analizar Empleos"

5. **Revisa Resultados**
   - Puntuación de compatibilidad general (0-100)
   - Habilidades coincidentes/faltantes destacadas
   - Ofertas de empleos clasificadas con puntuaciones individuales

## 📊 Referencia de API

### POST /scrape
Analiza empleos desde una URL de LinkedIn.

**Solicitud:**
```json
{
  "url": "https://www.linkedin.com/jobs/search/?keywords=python",
  "mode": "static",
  "target_role": "Ingeniero Backend Senior",
  "include_terms": ["python", "fastapi"],
  "exclude_terms": ["legacy"],
  "remote_preference": "remoto"
}
```

**Respuesta:**
```json
{
  "success": true,
  "analysis": {
    "score": 85,
    "verdict": "Encaja",
    "target_role": "Ingeniero Backend Senior",
    "seniority": "nivel-medio",
    "remote_match": true,
    "matched_include": ["python", "fastapi"],
    "matched_exclude": [],
    "missing_include": ["kubernetes"],
    "matched_role_terms": ["backend", "ingeniero"],
    "reasons": ["Fuerte experiencia en Python", "Posición remota"]
  },
  "offers": [
    {
      "title": "Ingeniero Backend",
      "url": "...",
      "score": 88,
      "verdict": "Encaja",
      "seniority": "nivel-medio",
      "remote_match": true,
      "matched_include": ["python", "docker"],
      "matched_exclude": [],
      "matched_role_terms": ["backend"],
      "reasons": ["Coincidencia perfecta", "Todas las habilidades requeridas"]
    }
  ]
}
```

**Documentación Interactiva de API:** http://localhost:8000/docs (cuando el backend está en ejecución)

## 🛠️ Desarrollo

### Comandos del Frontend
```bash
cd frontend

npm run dev              # Inicia servidor de desarrollo (http://localhost:5173)
npm run build           # Compilación para producción
npm run preview         # Vista previa de compilación de producción
npm run lint            # Verifica estilo de código
npx tsc --noEmit        # Verificación de tipos
```

### Comandos del Backend
```bash
cd backend

python main.py                              # Inicia servidor
uvicorn main:app --reload --port 8001      # Con recarga automática en puerto diferente
```

### Agregar Nueva Característica (Ejemplo)

**1. Frontend** (src/App.tsx + ScrapeControlPanel.tsx):
```tsx
const [nuevoField, setNuevoField] = useState('')

// Añade al formulario:
<label className="field">
  <span>Nuevo Campo</span>
  <input value={nuevoField} onChange={(e) => setNuevoField(e.target.value)} />
</label>

// Añade a la llamada de API:
body: JSON.stringify({
  ...camposExistentes,
  nuevo_field: nuevoField,
})
```

**2. Backend** (main.py):
```python
class ScrapeRequest(BaseModel):
    nuevo_field: str = ""

@app.post("/scrape")
def scrape(req: ScrapeRequest):
    # Usa req.nuevo_field
    pass
```

### Sistema de Diseño

**Colores** (src/index.css):
- `--text`: #6b7280 (Texto del cuerpo)
- `--text-h`: #0f172a (Títulos)
- `--accent`: #ff6a3d (Acción primaria)
- `--success`: #10b981 (Positivo)
- `--warning`: #f59e0b (Advertencia)
- `--danger`: #ef4444 (Error)

**Espaciado**: Unidad base de 8px
**Puntos de corte**: 768px (tablet), 1200px (desktop)

## 🐛 Solución de Problemas

| Problema | Solución |
|----------|----------|
| **Puerto 8000 en uso** | `uvicorn main:app --port 8001` |
| **No se puede conectar al backend** | Verifica que el backend se está ejecutando en :8000; Verifica CORS en main.py |
| **Fallo de inicio de sesión de LinkedIn** | Verifica credenciales en .env; Verifica configuración de seguridad de la cuenta |
| **Playwright no encontrado** | Ejecuta `playwright install` |
| **Fallo en compilación de npm** | `rm -rf node_modules && npm install && npm run build` |
| **Errores de TypeScript** | `npx tsc --noEmit` para ver todos los errores |
| **Frontend no se carga** | Verifica consola del navegador (F12); Verifica backend en :8000/docs |

## 📋 Modos de Extracción

### Estático (Recomendado para la mayoría de páginas)
- Usa BeautifulSoup para analizar HTML
- Rápido: 2-5 segundos
- Sin navegador necesario
- Bueno para páginas simples
- **Usa cuando:** La página se carga sin JavaScript

### Dinámico (Para páginas con mucho JavaScript)
- Usa Playwright para automatización de navegador
- Más lento: 8-15 segundos
- Renderiza JavaScript
- Bueno para desplazamiento infinito
- **Usa cuando:** La página requiere ejecución de JavaScript

## 🎨 Características del Frontend

### Diseño Profesional
✓ Paleta de colores moderna
✓ Colores de estado semánticos
✓ Diseño responsivo (móvil/tablet/escritorio)
✓ Transiciones suaves
✓ Jerarquía visual clara
✓ UX enfocada en desarrolladores

### Componentes
- **HeroPanel**: Descripción general del proyecto + estadísticas de la última ejecución
- **ScrapeControlPanel**: Formulario para URL + filtros + selector de modo
- **ScrapeResultsPanel**: Análisis + ofertas de empleos clasificadas

## 🔐 Notas de Seguridad

⚠️ **Importante:**
- `.env` contiene credenciales - NUNCA commits a git
- `.env` está en `.gitignore` - no cambies esto
- Solo se ejecuta en `http://localhost` (local únicamente)
- Respeta los Términos de Servicio de LinkedIn

## 📈 Rendimiento

| Operación | Tiempo |
|-----------|--------|
| Extracción estática | 2-5 seg |
| Extracción dinámica | 8-15 seg |
| Análisis | < 1 seg |
| Renderización de UI | < 1 seg |

**Optimiza:**
- Usa modo Estático cuando sea posible
- Ajusta `LINKEDIN_BLOCK_SIZE` (más pequeño = más rápido)
- Aumenta los timeouts si las páginas son lentas

## 🚢 Implementación

### Compilar Frontend
```bash
cd frontend
npm run build
# Genera carpeta dist/ lista para alojar
```

### Lista de Verificación para Producción
- [ ] Frontend se compila: `npm run build`
- [ ] Sin errores de TypeScript: `npx tsc --noEmit`
- [ ] Las pruebas del backend pasan
- [ ] .env configurado con credenciales de producción
- [ ] CORS permite el dominio de producción
- [ ] Variables de entorno configuradas
- [ ] Credenciales de LinkedIn válidas

## 📚 Stack Tecnológico

**Frontend:**
- React 19.2.5
- TypeScript 6.0.2
- Vite 8.0.10
- CSS (sin frameworks - CSS moderno puro)

**Backend:**
- FastAPI
- Uvicorn
- BeautifulSoup4 (extracción estática)
- Playwright (extracción dinámica)
- Pydantic (validación)

## 🔄 Flujo de Trabajo

```
1. El usuario ingresa URL de LinkedIn
   ↓
2. El frontend envía a punto final /scrape
   ↓
3. Backend extrae la página (estática o dinámica)
   ↓
4. Analiza la compatibilidad del trabajo usando el perfil
   ↓
5. Clasifica las ofertas de empleo por puntuación
   ↓
6. Devuelve análisis detallado + ofertas
   ↓
7. El frontend muestra resultados con puntuación
   ↓
8. El usuario ve oportunidades clasificadas con razones
```

## 🎯 Puntuación de Compatibilidad

**Puntuación Base:** 50 puntos

**Adiciones:**
- +5 por habilidad requerida coincidente
- +15 si el título del rol coincide
- +10 si la preferencia remota coincide

**Sustracciones:**
- -10 por término excluido encontrado
- -2 por habilidad requerida faltante

**Veredictos:**
- **Encaja** (70+): Excelente coincidencia - Recomendado
- **Revisar** (40-69): Considerar - Vale la pena mirar
- **No conviene** (<40): Saltar - Mala coincidencia

## 🆘 Preguntas Frecuentes

**P: ¿Cómo me autentico con LinkedIn?**
R: Credenciales en `.env` - el backend maneja el inicio de sesión automáticamente

**P: ¿Puedo cambiar el algoritmo de puntuación?**
R: Sí, edita `backend/scraper.py` - función `analyze_job_fit()`

**P: ¿Por qué el modo dinámico es lento?**
R: Abre un navegador real para ejecutar JavaScript

**P: ¿Cómo agrego más empleos para analizar?**
R: Modifica la URL de LinkedIn para mostrar más resultados en la página

**P: ¿Puedo ejecutar esto en un servidor?**
R: Sí, pero el frontend debe usar proxy a través de tu dominio (problema de CORS de lo contrario)

## 📞 Soporte

**Verifica estos primero:**
1. Consola del navegador (F12 → pestaña Console)
2. Salida del terminal del backend
3. Configuración de `.env`
4. Sección de Solución de Problemas anterior

**Verifica la configuración:**
- Backend en ejecución: `curl http://localhost:8000/docs`
- Frontend en ejecución: Abre `http://localhost:5173`
- API respondiendo: Verifica pestaña Red en DevTools

## 📝 Detalles de Componentes

### HeroPanel (src/components/HeroPanel.tsx)
- Muestra el título y descripción del proyecto
- Muestra el timestamp de la última ejecución
- Muestra métricas (empleos analizados, puntuación promedio, mejor coincidencia)
- Usa estilos hero para impacto

### ScrapeControlPanel (src/components/ScrapeControlPanel.tsx)
- Campo de entrada de URL con validación
- Acceso rápido a URLs de muestra
- Bloque de filtro con:
  - Entrada de rol objetivo
  - Términos incluir/excluir (áreas de texto)
  - Selector de preferencia remota
- Toggle de modo (Estático/Dinámico)
- Botón Enviar (deshabilitado mientras se carga)
- Visualización de errores
- Texto de ayuda con punto final de API

### ScrapeResultsPanel (src/components/ScrapeResultsPanel.tsx)
- Tarjeta de análisis general con puntuación
- Habilidades coincidentes destacadas (verde)
- Términos excluidos destacados (rojo)
- Lista de ofertas de empleos clasificadas
- Puntuación de oferta individual
- Enlaces a publicaciones de empleos en LinkedIn
- Estado vacío cuando no hay datos

## 🎓 Recursos de Aprendizaje

- **Frontend:** Documentos de React en react.dev
- **Backend:** Documentos de FastAPI en fastapi.tiangolo.com
- **Extracción:** Documentos de BeautifulSoup y Playwright
- **TypeScript:** typescriptlang.org

## 📊 Referencia de Tamaño de Archivo

| Componente | Tamaño |
|------------|--------|
| CSS del Frontend | 14.08 KB |
| JS del Frontend | 205.79 KB |
| Total compilado | ~220 KB |

## 🔗 Enlaces

- **Documentación de API**: http://localhost:8000/docs
- **Frontend**: http://localhost:5173
- **Repositorio**: [Tu URL de repo]

## ✅ Indicadores de Éxito

Después de la configuración, deberías ver:
- ✓ Backend en ejecución en puerto 8000
- ✓ Frontend accesible en localhost:5173
- ✓ UI profesional con diseño limpio
- ✓ Sin errores en la consola
- ✓ Puedes ingresar URL de empleo
- ✓ Los resultados se muestran con puntuaciones

## 🚀 Pasos Siguientes

1. **Configura Perfil** - Edita `.env` con tu rol objetivo, habilidades, preferencias
2. **Prueba Diferentes URLs** - Prueba varias búsquedas de empleos
3. **Explora Características** - Prueba filtros, modos, diferentes páginas de LinkedIn
4. **Personaliza** - Modifica la puntuación, UI, o agrega características
5. **Implementa** - Sigue la lista de verificación de implementación cuando esté listo

## 📄 Información de Versión

- **Versión**: 1.0.0
- **Última Actualización**: 2026-04-24
- **Estado**: Listo para Producción

---

**¿Listo para empezar?** ¡Sigue la sección de [Inicio Rápido](#-inicio-rápido-5-minutos) arriba!

**¿Dudas?** Consulta la sección de [Solución de Problemas](#-solución-de-problemas) o [Preguntas Frecuentes](#-preguntas-frecuentes).
