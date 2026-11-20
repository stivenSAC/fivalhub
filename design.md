# FivalHub — Sistema de Diseño y Experiencia de Usuario (`design.md`)

> **Principio rector:** Claridad editorial para quien empieza, precisión de terminal para quien analiza. FivalHub debe sentirse como un producto financiero contemporáneo de alta confianza (inspirado en la limpieza de Stripe/Wise y la densidad inteligente de Koyfin/Linear), evitando por completo la estética genérica de plantillas de IA.

---

## 1. Filosofía Visual: Modelo Híbrido de Densidad Dual

El gran reto de FivalHub es servir a **principiantes** y **usuarios avanzados** en la misma interfaz sin duplicar páginas ni saturar la vista inicial.

### Cómo funciona el Modelo Híbrido
1. **Capa Esencial (por defecto):**
   - Muestra los **4 a 6 datos vitales** de cualquier entidad (ej. en una acción: Precio actual, Variación %, Capitalización, Sector, Gráfico limpio y Contexto/Resumen breve).
   - Etiquetas comprensibles y tooltips explicativos en términos técnicos (ej. *PER*, *TER*, *Drawdown*).
   - Cero ruido visual: espaciado generoso, jerarquía tipográfica clara y foco en la tendencia.
2. **Interruptor "Vista Detallada / Pro" (Toggle persistente por usuario):**
   - Disponible en encabezados de Mercados, Fichas de Instrumentos, Comparadores y Portafolios.
   - Al activarse, expande sin recargar la página: tablas densas multi-columna, ratios fundamentales completos, métricas de riesgo (volatilidad, Sharpe, max drawdown), libros de transacciones y controles avanzados de gráficos (velas, medias móviles, volumen, comparación porcentual en Apache ECharts).

---

## 2. Tema de Color: Light Mode por Defecto + Dark Mode

- **Modo predeterminado:** **Light Mode** (transmite confianza institucional, legibilidad diurna en tablas y cercanía para usuarios nuevos).
- **Selector de tema:** Toggle accesible en el Header (`Light` / `Dark` / `Sistema`), persistido en `localStorage` y sincronizado en `UserPreference` para usuarios autenticados.

---

## 3. Propuestas de Paleta de Colores (Verde Financiero + Sector Mercados)

A continuación se presentan **3 propuestas cromáticas** basadas en el verde como color ancla de marca, combinadas con neutros y acentos propios del sector financiero. Se recomienda la **Propuesta A** como base oficial, dejando B y C como alternativas por si el equipo prefiere un tono más clásico o más tecnológico.

### Propuesta A (Recomendada): *Esmeralda Institucional + Pizarra Financiera*
Equilibrio entre modernidad fintech, confianza bancaria y alta legibilidad en tablas de datos.

| Rol del Token | Light Mode (Default) | Dark Mode | Uso principal |
|---|---|---|---|
| **Primary (Verde Esmeralda)** | `#0F766E` *(Teal/Emerald profundo)* | `#14B8A6` | Botones primarios, enlaces activos, foco, branding FivalHub. |
| **Primary Hover** | `#115E59` | `#2DD4BF` | Estados hover/active de acciones principales. |
| **Accent (Verde Menta / Crecimiento)** | `#059669` | `#10B981` | Badges positivos, indicadores de meta cumplida, highlights. |
| **Background Base** | `#F8FAFC` *(Slate 50)* | `#0B1117` *(Obsidian Slate)* | Fondo general de la aplicación (evita el blanco puro `#FFF` fatigante). |
| **Surface / Card** | `#FFFFFF` | `#131C26` | Tarjetas, paneles, tablas, modales. |
| **Border / Divider** | `#E2E8F0` | `#1E293B` | Líneas finas (`1px`) de separación en tablas y cards. |
| **Text Primary** | `#0F172A` *(Slate 900)* | `#F1F5F9` | Títulos, cifras principales, tickers. |
| **Text Secondary** | `#475569` *(Slate 600)* | `#94A3B8` | Etiquetas, fuentes, timestamps, subtítulos. |
| **Secondary Brand (Azul Marino / Confianza)** | `#1E3A8A` | `#3B82F6` | Gráficos comparativos, categorías de renta fija/bonos, enlaces de academia. |

### Propuesta B: *Verde Bosque Clásico + Oro Sutil (Banca Privada)*
Más tradicional, sobria y patrimonial. Ideal si se quiere proyectar sensación de gestora de patrimonio o análisis macro.

- **Primary:** `#14532D` (Light) / `#22C55E` (Dark)
- **Accent secundario (Dorado/Ámbar):** `#B45309` (Light) / `#F59E0B` (Dark) — ideal para destacar planes Premium, materias primas (oro) y alertas clave.
- **Background:** `#F9FAFB` (Light) / `#0C120E` (Dark)
- **Surface:** `#FFFFFF` (Light) / `#141E18` (Dark)

### Propuesta C: *Verde Jade + Grafito Terminal (Fintech Analítico)*
Más vibrante y orientada a trading, cripto y gráficos en tiempo real.

- **Primary:** `#047857` (Light) / `#34D399` (Dark)
- **Accent secundario (Azul Eléctrico / Cian):** `#0284C7` (Light) / `#38BDF8` (Dark)
- **Background:** `#F4F6F8` (Light) / `#090D12` (Dark)
- **Surface:** `#FFFFFF` (Light) / `#111821` (Dark)

---

### Colores Semánticos de Mercado (Inmutables en las 3 propuestas)
Para evitar confusiones universales en finanzas, los colores de mercado **no se mezclan** con el color de marca para botones destructivos:

- **Alcista / Ganancia (`bullish`):** `#16A34A` (Light) / `#22C55E` (Dark) con fondo suave `#DCFCE7` / `rgba(34,197,94,0.12)`.
- **Bajista / Pérdida (`bearish`):** `#DC2626` (Light) / `#EF4444` (Dark) con fondo suave `#FEE2E2` / `rgba(239,68,68,0.12)`.
- **Neutral / Sin cambio:** `#64748B` (Light) / `#94A3B8` (Dark).
- **Advertencia / Dato Retrasado (`delayed` / `stale`):** `#D97706` (Light) / `#FBBF24` (Dark).
- **Asistente IA (`intelligence`):** Gradiente sutil o acento `#0D9488` → `#2563EB` (sin abuso de morados/neones genéricos).

---

## 4. Tipografía y Reglas Numéricas

En finanzas, la alineación y lectura rápida de números es crítica:

- **Fuente Principal (UI y texto):** `Plus Jakarta Sans` o `Inter` (limpia, geométrica, excelente en español e inglés).
- **Fuente Numérica / Datos Financieros:** `JetBrains Mono` o `Inter` con **`font-variant-numeric: tabular-nums`** obligatorio en:
  - Precios y cotizaciones.
  - Porcentajes de variación (`+2.45%`, `-0.82%`).
  - Tablas de portafolio, flujos de caja y calculadoras.
  - Ejes de gráficos y tooltips.
- **Reglas de formato por idioma (`i18n`):**
  - El usuario puede configurar `decimal_separator` y moneda preferida, pero por defecto se adapta al locale (`es`: `1.234,56` | `en`: `1,234.56`), siempre con símbolo o código ISO 4217 explícito (`USD`, `EUR`, `COP`, `MXN`).

---

## 5. Layout y Arquitectura de Navegación

### Estructura Desktop (`>= 1024px`)
1. **Sidebar izquierda (240px expandida / 68px colapsada):**
   - Agrupada lógicamente (no una lista plana interminable):
     - *Explorar:* Inicio, Mercados, Investigación (Comparadores / Brokers).
     - *Mi Espacio:* Portafolios, Finanzas Personales, Favoritos y Alertas.
     - *Herramientas y Saber:* Calculadoras, Economía / Calendario / Noticias, Academia.
     - *Asistente:* Inteligencia FivalHub.
2. **Header superior (56px de alto, sticky):**
   - **Buscador Global (`Cmd/Ctrl + K`):** Busca tickers, nombres, ISIN, calculadoras y conceptos en un solo modal rápido.
   - **Controles globales:** Selector de Moneda de visualización (`USD`, `EUR`, etc.), Selector de Idioma (`ES` / `EN`), Toggle `Light / Dark`, Notificaciones y Perfil.
3. **Área Central:** Contenido principal con ancho máximo controlado (`max-w-7xl`) en vistas editoriales/calculadoras y fluido en tablas de mercado.
4. **Panel Contextual Derecho (opcional / colapsable):** Para abrir el Asistente de IA o la Watchlist rápida sin abandonar el gráfico actual.

### Responsive (`Tablet` y `Móvil < 768px`)
- Sidebar reemplazada por **Bottom Navigation Bar** con 4 accesos clave (*Inicio, Mercados, Mi Espacio, IA*) + menú *Más*.
- Tablas financieras se transforman en **tarjetas compactas de 2 columnas** (Nombre/Ticker a la izquierda, Precio + Variación % a la derecha) o scroll horizontal con primera columna fija (`sticky left-0`).

---

## 6. Reglas de Componentes (`shadcn/ui` + `Apache ECharts`)

1. **Cero tarjetas decorativas vacías:** Cada card debe aportar un dato, una acción o una comparación. Nada de sombras pesadas ni bordes redondeados excesivos (`radius: 8px` en cards, `6px` en botones/inputs).
2. **Transparencia de frescura en todo dato de mercado:**
   - Toda ficha o tabla muestra un micro-badge discreto con la fuente y frescura: ej. `EOD · Finnhub · 19 Nov` o `15m delay · 14:30 UTC`.
3. **Gráficos con Apache ECharts:**
   - **Modo Esencial:** Área limpia con línea de tendencia, crosshair interactivo, selector de rango (`1D`, `1W`, `1M`, `1Y`, `5Y`, `MAX`) y línea punteada de precio de referencia.
   - **Modo Pro:** Velas japonesas (Candlestick), histograma de volumen inferior, comparativa normalizada base 100 entre múltiples activos y zoom por rango (`dataZoom`).
4. **Estados obligatorios en toda pantalla:**
   - **Loading:** Skeletons que respetan exactamente la geometría de la tabla o gráfico (sin spinners centrados genéricos).
   - **Empty State:** Mensaje claro + acción directa (ej. *"Aún no tienes transacciones en este portafolio. Registrar primera operación"*).
   - **Error / Dato no disponible:** Nunca mostrar `0` o `NaN` cuando falta un dato. Mostrar `—` o `N/D` con tooltip explicativo.

---

## 7. Checklist Anti-"Plantilla Genérica de IA"

Al diseñar o revisar nuevas pantallas de FivalHub, rechazar automáticamente si presenta:
- Gradientes neón morado/azul sin relación con la paleta verde financiera.
- Hero sections gigantes con ilustraciones genéricas 3D en páginas de trabajo.
- Métricas sin unidad, sin moneda, sin fecha o sin alineación tabular (`tabular-nums`).
- Uso de `alert()` nativos o modales inconsistentes fuera de `shadcn/ui`.
- Textos en inglés mezclados con español (todo pasa por `i18n`).
