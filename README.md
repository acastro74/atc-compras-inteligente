# 🛒 Asistente de Compras Inteligente - ATC Tecnoval

Sistema automatizado para generar sugerencias de compra basadas en análisis de inventario, ventas históricas y presupuesto disponible.

## 🚀 Demo en Vivo

**[👉 Acceder al Dashboard](https://tu-app.streamlit.app)** _(se actualizará después del deployment)_

## 📊 Características

- ✅ **Análisis Automático**: Procesa inventario, ventas y compras históricas
- 📈 **Dashboard Interactivo**: Visualización clara de KPIs y métricas
- 🎯 **Clasificación Inteligente**: Sistema de semáforo (Crítico/Riesgo/Normal/Sobre-stock)
- 💰 **Ajuste a Presupuesto**: Prioriza compras críticas dentro del presupuesto
- 📥 **Exportación**: Descarga sugerencias en Excel o CSV
- ⚙️ **Configurable**: Ajusta parámetros según necesidades

## 🎯 ¿Cómo Usar?

1. **Accede al dashboard** usando el link de arriba
2. **Carga tu archivo Excel** con las 5 hojas requeridas:
   - INVENTARIO
   - COMPRAS
   - VENTAS
   - COSTOS (inventado)
   - PRESUPUESTO (inventado)
3. **Explora los resultados**:
   - 📊 Resumen Ejecutivo: KPIs y gráficos generales
   - 🛒 Workbench de Compras: Tabla detallada con filtros
4. **Exporta sugerencias** en Excel o CSV

## 📋 Formato del Archivo Excel

### INVENTARIO
- ARTICULO, DESCRIPCION, MARCA, EXISTENCIA, TRANSITO

### COMPRAS
- ORDEN_COMPRA, ARTICULO, DESCRIPCION, CANTIDAD_RECIBIDA, FECHA, MARCA

### VENTAS
- FACTURA, ARTICULO, DESCRIPCION, CANTIDAD, FECHA, MARCA

### COSTOS (inventado)
- ARTICULO, COSTO_UNITARIO (inventado), MONEDA (inventado), PROVEEDOR_PRINCIPAL (inventado)

### PRESUPUESTO (inventado)
- AÑO (inventado), MES (inventado), PRESUPUESTO_MENSUAL_USD (inventado)

## 📐 Lógica de Cálculo

### Métricas Principales

- **DPM (Demanda Promedio Mensual)**: Total ventas / Meses de historial
- **Lead Time**: Promedio de días entre compras consecutivas
- **Cobertura**: (Existencia + Tránsito) / DPM
- **Punto de Reorden**: DPM × (LT/30) × (1 + Margen)
- **Cantidad Sugerida**: max(0, (DPM × Horizonte × (1 + Margen)) - Stock Total)

### Sistema de Clasificación

| Estado | Condición | Acción |
|--------|-----------|--------|
| 🔴 **CRÍTICO** | Cobertura ≤ LT | Compra urgente |
| 🟡 **RIESGO** | LT < Cobertura ≤ LT × 2 | Monitorear |
| 🟢 **NORMAL** | Cobertura > LT × 2 | Stock adecuado |
| ⚪ **SOBRE-STOCK** | Cobertura > 12 meses | Exceso |

## 🔧 Instalación Local (Opcional)

Si prefieres ejecutarlo localmente:

```bash
# Clonar repositorio
git clone https://github.com/tu-usuario/atc-compras.git
cd atc-compras

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar
streamlit run app.py
```

## 📞 Soporte

Para consultas o soporte técnico, contacta al administrador del sistema.

## 📄 Licencia

Uso interno exclusivo de ATC Tecnoval.

---

**Versión**: 1.0  
**Desarrollado para**: ATC Tecnoval  
**Tecnología**: Python, Streamlit, Pandas, Plotly
