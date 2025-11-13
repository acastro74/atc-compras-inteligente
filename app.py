"""
Dashboard de Asistente de Compras ATC Tecnoval
Interfaz web simple y efectiva con Streamlit
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from compras_engine import ComprasEngine

# Configuración de página
st.set_page_config(
    page_title="Asistente de Compras - ATC Tecnoval",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado
st.markdown("""
<style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .critical { color: #ff4b4b; font-weight: bold; }
    .warning { color: #ffa500; font-weight: bold; }
    .success { color: #00cc00; font-weight: bold; }
    .info { color: #808080; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def cargar_engine(excel_path):
    """Carga el motor de análisis (con cache)"""
    return ComprasEngine(excel_path)

def mostrar_resumen(engine):
    """Pantalla 1: Resumen / Dashboard"""
    st.title("📊 Resumen Ejecutivo - Compras Inteligentes")
    
    # Calcular métricas
    with st.spinner('Calculando métricas...'):
        engine.calcular_metricas()
        kpis = engine.obtener_kpis()
    
    # Fila 1: KPIs principales
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Artículos", f"{kpis['total_articulos']:,}")
    
    with col2:
        st.metric("🔴 Críticos", f"{kpis['criticos']:,}", 
                  delta=None, delta_color="inverse")
    
    with col3:
        st.metric("🟡 En Riesgo", f"{kpis['riesgo']:,}")
    
    with col4:
        st.metric("🟢 Normales", f"{kpis['normal']:,}")
    
    with col5:
        st.metric("⚪ Sobre-stock", f"{kpis['sobrestock']:,}")
    
    st.divider()
    
    # Fila 2: Presupuesto y sugerencias
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("💰 Presupuesto Mensual", f"${kpis['presupuesto_mensual']:,.0f}")
    
    with col2:
        monto_sugerido = kpis['monto_sugerido']
        delta_pct = ((monto_sugerido - kpis['presupuesto_mensual']) / kpis['presupuesto_mensual'] * 100)
        st.metric("🎯 Monto Sugerido", f"${monto_sugerido:,.0f}", 
                  delta=f"{delta_pct:+.1f}%",
                  delta_color="inverse" if delta_pct > 0 else "normal")
    
    with col3:
        st.metric("📦 Artículos a Comprar", f"{kpis['articulos_comprar']:,}")
    
    st.divider()
    
    # Gráficos
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Distribución por Estado")
        
        estados_data = pd.DataFrame({
            'Estado': ['Crítico', 'Riesgo', 'Normal', 'Sobre-stock'],
            'Cantidad': [kpis['criticos'], kpis['riesgo'], kpis['normal'], kpis['sobrestock']],
            'Color': ['#ff4b4b', '#ffa500', '#00cc00', '#808080']
        })
        
        fig = px.bar(estados_data, x='Estado', y='Cantidad', color='Estado',
                     color_discrete_map={
                         'Crítico': '#ff4b4b',
                         'Riesgo': '#ffa500',
                         'Normal': '#00cc00',
                         'Sobre-stock': '#808080'
                     })
        fig.update_layout(showlegend=False, height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🏢 Top 10 Marcas por Artículos Críticos + Riesgo")
        
        resultados = engine.resultados
        criticos_riesgo = resultados[resultados['ESTADO'].isin(['🔴 Crítico', '🟡 Riesgo'])]
        top_marcas = criticos_riesgo.groupby('MARCA').size().reset_index(name='Cantidad')
        top_marcas = top_marcas.sort_values('Cantidad', ascending=False).head(10)
        
        fig = px.bar(top_marcas, x='Cantidad', y='MARCA', orientation='h',
                     color='Cantidad', color_continuous_scale='Reds')
        fig.update_layout(showlegend=False, height=350)
        st.plotly_chart(fig, use_container_width=True)
    
    # Alertas destacadas
    st.divider()
    st.subheader("⚠️ Alertas Críticas")
    
    if kpis['criticos'] > 0:
        criticos = resultados[resultados['ESTADO'] == '🔴 Crítico'].sort_values('COBERTURA_MESES').head(5)
        
        for _, item in criticos.iterrows():
            col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
            
            with col1:
                st.markdown(f"**{item['ARTICULO']}** - {item['DESCRIPCION'][:60]}")
            with col2:
                st.markdown(f"Stock: **{item['STOCK_TOTAL']:.0f}**")
            with col3:
                st.markdown(f"Cobertura: **{item['COBERTURA_MESES']:.1f} meses**")
            with col4:
                st.markdown(f"Sugerido: **{item['CANTIDAD_SUGERIDA']:.0f}**")
    else:
        st.success("✅ No hay artículos en estado crítico")

def mostrar_workbench(engine):
    """Pantalla 2: Workbench de Compras"""
    st.title("🛒 Workbench de Compras")
    
    if engine.resultados is None:
        engine.calcular_metricas()
    
    resultados = engine.resultados.copy()
    
    # Barra lateral con filtros
    st.sidebar.header("🔍 Filtros")
    
    # Filtro por estado
    estados = ['Todos'] + sorted(resultados['ESTADO'].unique().tolist())
    estado_filtro = st.sidebar.selectbox("Estado", estados)
    
    # Filtro por marca
    marcas = ['Todas'] + sorted(resultados['MARCA'].unique().tolist())
    marca_filtro = st.sidebar.selectbox("Marca", marcas)
    
    # Filtro por texto
    texto_filtro = st.sidebar.text_input("Buscar artículo o descripción")
    
    # Solo artículos con sugerencias
    solo_sugerencias = st.sidebar.checkbox("Solo artículos con sugerencia de compra", value=False)
    
    st.sidebar.divider()
    
    # Ajuste de presupuesto
    st.sidebar.header("💰 Ajuste de Presupuesto")
    
    kpis = engine.obtener_kpis()
    presupuesto = st.sidebar.number_input(
        "Presupuesto disponible (USD)",
        min_value=0.0,
        value=float(kpis['presupuesto_mensual']),
        step=1000.0
    )
    
    if st.sidebar.button("🎯 Ajustar al Presupuesto", type="primary"):
        resultados = engine.ajustar_presupuesto(presupuesto)
        st.sidebar.success(f"✅ Ajustado a ${presupuesto:,.0f}")
    
    # Aplicar filtros
    df_filtrado = resultados.copy()
    
    if estado_filtro != 'Todos':
        df_filtrado = df_filtrado[df_filtrado['ESTADO'] == estado_filtro]
    
    if marca_filtro != 'Todas':
        df_filtrado = df_filtrado[df_filtrado['MARCA'] == marca_filtro]
    
    if texto_filtro:
        mask = (
            df_filtrado['ARTICULO'].astype(str).str.contains(texto_filtro, case=False) |
            df_filtrado['DESCRIPCION'].str.contains(texto_filtro, case=False, na=False)
        )
        df_filtrado = df_filtrado[mask]
    
    if solo_sugerencias:
        df_filtrado = df_filtrado[df_filtrado['CANTIDAD_SUGERIDA'] > 0]
    
    # Información de filtros
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.info(f"📋 Mostrando **{len(df_filtrado):,}** de **{len(resultados):,}** artículos")
    with col2:
        total_sugerido = df_filtrado['COSTO_SUGERIDO'].sum()
        st.metric("Total Sugerido", f"${total_sugerido:,.0f}")
    with col3:
        if 'COSTO_AJUSTADO' in df_filtrado.columns:
            total_ajustado = df_filtrado['COSTO_AJUSTADO'].sum()
            st.metric("Total Ajustado", f"${total_ajustado:,.0f}")
    
    st.divider()
    
    # Tabla principal
    # Preparar DataFrame para mostrar
    df_display = df_filtrado[[
        'ESTADO', 'ARTICULO', 'DESCRIPCION', 'MARCA', 
        'EXISTENCIA', 'TRANSITO', 'STOCK_TOTAL', 'DPM',
        'COBERTURA_MESES', 'FECHA_AGOTAMIENTO', 'LEAD_TIME_DIAS',
        'CANTIDAD_SUGERIDA', 'COSTO_USD', 'COSTO_SUGERIDO'
    ]].copy()
    
    # Formatear fecha
    df_display['FECHA_AGOTAMIENTO'] = df_display['FECHA_AGOTAMIENTO'].apply(
        lambda x: x.strftime('%Y-%m-%d') if pd.notna(x) else 'N/A'
    )
    
    # Renombrar columnas
    df_display.columns = [
        'Estado', 'Artículo', 'Descripción', 'Marca',
        'Existencia', 'Tránsito', 'Stock Total', 'DPM',
        'Cobertura (m)', 'Fecha Agotamiento', 'Lead Time (d)',
        'Cant. Sugerida', 'Costo Unit. ($)', 'Costo Total ($)'
    ]
    
    # Ordenar por estado (crítico primero) y cobertura
    priority = {'🔴 Crítico': 0, '🟡 Riesgo': 1, '🟢 Normal': 2, '⚪ Sobre-stock': 3}
    df_display['_priority'] = df_display['Estado'].map(priority)
    df_display = df_display.sort_values(['_priority', 'Cobertura (m)'])
    df_display = df_display.drop('_priority', axis=1)
    
    # Mostrar tabla con estilo
    st.dataframe(
        df_display,
        use_container_width=True,
        height=500,
        column_config={
            "Estado": st.column_config.TextColumn("Estado", width="small"),
            "Artículo": st.column_config.TextColumn("Artículo", width="medium"),
            "Descripción": st.column_config.TextColumn("Descripción", width="large"),
            "Costo Unit. ($)": st.column_config.NumberColumn("Costo Unit. ($)", format="$%.2f"),
            "Costo Total ($)": st.column_config.NumberColumn("Costo Total ($)", format="$%,.0f"),
            "Cobertura (m)": st.column_config.NumberColumn("Cobertura (m)", format="%.1f"),
            "DPM": st.column_config.NumberColumn("DPM", format="%.1f"),
        }
    )
    
    # Botón de exportación
    st.divider()
    
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col2:
        csv = df_display.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Exportar a CSV",
            data=csv,
            file_name=f"sugerencias_compra_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
        )
    
    with col3:
        # Exportar Excel
        from io import BytesIO
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            df_display.to_excel(writer, sheet_name='Sugerencias', index=False)
        
        st.download_button(
            label="📊 Exportar a Excel",
            data=buffer.getvalue(),
            file_name=f"sugerencias_compra_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

def main():
    """Aplicación principal"""
    
    # Logo y título en sidebar
    st.sidebar.title("🛒 ATC Tecnoval")
    st.sidebar.markdown("**Asistente de Compras Inteligente**")
    st.sidebar.divider()
    
    # Selector de archivo
    st.sidebar.header("📁 Fuente de Datos")
    
    uploaded_file = st.sidebar.file_uploader(
        "Cargar archivo Excel",
        type=['xlsx'],
        help="Sube el archivo con las hojas: INVENTARIO, COMPRAS, VENTAS, COSTOS, PRESUPUESTO"
    )
    
    if uploaded_file is not None:
        # Guardar archivo temporalmente
        with open("/tmp/datos_compras.xlsx", "wb") as f:
            f.write(uploaded_file.getbuffer())
        excel_path = "/tmp/datos_compras.xlsx"
    else:
        # Usar archivo por defecto si existe
        import os
        if os.path.exists("datos_demo.xlsx"):
            excel_path = "datos_demo.xlsx"
            st.sidebar.info("📌 Usando archivo de demo")
        else:
            st.sidebar.warning("⚠️ Por favor, carga un archivo Excel para comenzar")
            st.stop()
    
    # Cargar engine
    try:
        engine = cargar_engine(excel_path)
    except Exception as e:
        st.error(f"❌ Error al cargar datos: {str(e)}")
        st.stop()
    
    st.sidebar.divider()
    
    # Navegación
    st.sidebar.header("📍 Navegación")
    pagina = st.sidebar.radio(
        "Selecciona una vista:",
        ["📊 Resumen Ejecutivo", "🛒 Workbench de Compras"],
        label_visibility="collapsed"
    )
    
    st.sidebar.divider()
    
    # Parámetros
    with st.sidebar.expander("⚙️ Parámetros de Cálculo"):
        engine.horizonte_meses = st.number_input(
            "Horizonte de compra (meses)", 
            min_value=1, max_value=12, value=3
        )
        
        engine.margen_seguridad = st.slider(
            "Margen de seguridad (%)", 
            min_value=0, max_value=50, value=20
        ) / 100
        
        engine.umbral_sobrestock = st.number_input(
            "Umbral sobre-stock (meses)", 
            min_value=6, max_value=24, value=12
        )
        
        if st.button("🔄 Recalcular"):
            st.cache_resource.clear()
            st.rerun()
    
    # Información del sistema
    st.sidebar.divider()
    st.sidebar.caption(f"🕐 Actualizado: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    st.sidebar.caption("v1.0 - ATC Tecnoval")
    
    # Mostrar página seleccionada
    if pagina == "📊 Resumen Ejecutivo":
        mostrar_resumen(engine)
    else:
        mostrar_workbench(engine)

if __name__ == "__main__":
    main()
