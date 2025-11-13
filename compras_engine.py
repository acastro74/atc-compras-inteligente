"""
Motor de análisis y sugerencias de compra para ATC Tecnoval
Calcula métricas clave, clasifica inventario y genera recomendaciones
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Tuple, List

class ComprasEngine:
    
    def __init__(self, excel_path: str):
        """Inicializa el motor cargando datos desde Excel"""
        self.excel_path = excel_path
        self.inventario = pd.read_excel(excel_path, sheet_name='INVENTARIO')
        self.compras = pd.read_excel(excel_path, sheet_name='COMPRAS')
        self.ventas = pd.read_excel(excel_path, sheet_name='VENTAS')
        self.costos = pd.read_excel(excel_path, sheet_name='COSTOS (inventado)')
        self.presupuesto = pd.read_excel(excel_path, sheet_name='PRESUPUESTO (inventado)')
        
        # Parámetros por defecto
        self.horizonte_meses = 3
        self.margen_seguridad = 0.20
        self.umbral_sobrestock = 12
        
        # Convertir fechas
        self.compras['FECHA'] = pd.to_datetime(self.compras['FECHA'])
        self.ventas['FECHA'] = pd.to_datetime(self.ventas['FECHA'])
        
        self.resultados = None
        
    def calcular_dpm(self) -> pd.DataFrame:
        """Calcula demanda promedio mensual por artículo"""
        ventas_copy = self.ventas.copy()
        
        # Agrupar por artículo y mes
        ventas_copy['MES'] = ventas_copy['FECHA'].dt.to_period('M')
        ventas_mensuales = ventas_copy.groupby(['ARTICULO', 'MES'])['CANTIDAD'].sum().reset_index()
        
        # Calcular número de meses con actividad
        meses_activos = ventas_mensuales.groupby('ARTICULO')['MES'].nunique().reset_index()
        meses_activos.columns = ['ARTICULO', 'MESES_ACTIVOS']
        
        # Calcular total de ventas
        total_ventas = ventas_copy.groupby('ARTICULO')['CANTIDAD'].sum().reset_index()
        total_ventas.columns = ['ARTICULO', 'TOTAL_VENTAS']
        
        # Calcular DPM
        dpm = total_ventas.merge(meses_activos, on='ARTICULO', how='left')
        dpm['MESES_ACTIVOS'] = dpm['MESES_ACTIVOS'].fillna(1)
        dpm['DPM'] = dpm['TOTAL_VENTAS'] / dpm['MESES_ACTIVOS']
        
        return dpm[['ARTICULO', 'DPM', 'MESES_ACTIVOS']]
    
    def calcular_lead_time(self) -> pd.DataFrame:
        """Calcula tiempo promedio de entrega (Lead Time) por artículo"""
        compras_sorted = self.compras.sort_values(['ARTICULO', 'FECHA'])
        
        # Calcular diferencia de días entre compras consecutivas
        compras_sorted['DIAS_DESDE_ANTERIOR'] = compras_sorted.groupby('ARTICULO')['FECHA'].diff().dt.days
        
        # Promedio por artículo
        lt = compras_sorted.groupby('ARTICULO')['DIAS_DESDE_ANTERIOR'].mean().reset_index()
        lt.columns = ['ARTICULO', 'LEAD_TIME_DIAS']
        lt['LEAD_TIME_DIAS'] = lt['LEAD_TIME_DIAS'].fillna(30)  # Default 30 días
        
        return lt
    
    def calcular_metricas(self) -> pd.DataFrame:
        """Calcula todas las métricas y genera sugerencias"""
        # Base: inventario
        resultado = self.inventario.copy()
        
        # Unir DPM
        dpm = self.calcular_dpm()
        resultado = resultado.merge(dpm, on='ARTICULO', how='left')
        resultado['DPM'] = resultado['DPM'].fillna(0)
        
        # Unir Lead Time
        lt = self.calcular_lead_time()
        resultado = resultado.merge(lt, on='ARTICULO', how='left')
        resultado['LEAD_TIME_DIAS'] = resultado['LEAD_TIME_DIAS'].fillna(30)
        
        # Unir costos
        costos_clean = self.costos.copy()
        costos_clean.columns = ['ARTICULO', 'COSTO_UNITARIO', 'MONEDA', 'PROVEEDOR']
        resultado = resultado.merge(costos_clean, on='ARTICULO', how='left')
        resultado['COSTO_UNITARIO'] = resultado['COSTO_UNITARIO'].fillna(0)
        
        # Convertir todo a USD (simplificado: CRC/600)
        resultado['COSTO_USD'] = resultado.apply(
            lambda x: x['COSTO_UNITARIO'] if x['MONEDA'] == 'USD' 
            else x['COSTO_UNITARIO'] / 600, axis=1
        )
        
        # Calcular stock total
        resultado['STOCK_TOTAL'] = resultado['EXISTENCIA'] + resultado['TRANSITO']
        
        # Calcular cobertura en meses
        resultado['COBERTURA_MESES'] = resultado.apply(
            lambda x: x['STOCK_TOTAL'] / x['DPM'] if x['DPM'] > 0 else 999, axis=1
        )
        
        # Calcular punto de reorden
        resultado['PUNTO_REORDEN'] = resultado['DPM'] * (resultado['LEAD_TIME_DIAS'] / 30) * (1 + self.margen_seguridad)
        
        # Calcular fecha estimada de agotamiento
        resultado['FECHA_AGOTAMIENTO'] = resultado.apply(
            lambda x: datetime.now() + timedelta(days=int(x['COBERTURA_MESES'] * 30))
            if x['COBERTURA_MESES'] < 999 else None, axis=1
        )
        
        # Clasificar estado (semáforo)
        resultado['ESTADO'] = resultado.apply(self._clasificar_estado, axis=1)
        
        # Calcular cantidad sugerida
        resultado['CANTIDAD_SUGERIDA'] = resultado.apply(
            lambda x: max(0, (x['DPM'] * self.horizonte_meses * (1 + self.margen_seguridad)) - x['STOCK_TOTAL'])
            if x['DPM'] > 0 else 0, axis=1
        )
        
        # Calcular costo sugerido
        resultado['COSTO_SUGERIDO'] = resultado['CANTIDAD_SUGERIDA'] * resultado['COSTO_USD']
        
        # Redondear cantidades
        resultado['CANTIDAD_SUGERIDA'] = resultado['CANTIDAD_SUGERIDA'].round(0).astype(int)
        resultado['COBERTURA_MESES'] = resultado['COBERTURA_MESES'].round(1)
        resultado['DPM'] = resultado['DPM'].round(1)
        resultado['LEAD_TIME_DIAS'] = resultado['LEAD_TIME_DIAS'].round(0).astype(int)
        
        self.resultados = resultado
        return resultado
    
    def _clasificar_estado(self, row) -> str:
        """Clasifica el estado del inventario según cobertura y lead time"""
        cobertura = row['COBERTURA_MESES']
        lt_meses = row['LEAD_TIME_DIAS'] / 30
        
        if cobertura > self.umbral_sobrestock:
            return '⚪ Sobre-stock'
        elif cobertura <= lt_meses:
            return '🔴 Crítico'
        elif cobertura <= lt_meses * 2:
            return '🟡 Riesgo'
        else:
            return '🟢 Normal'
    
    def ajustar_presupuesto(self, presupuesto_disponible: float) -> pd.DataFrame:
        """Ajusta las cantidades sugeridas al presupuesto disponible"""
        if self.resultados is None:
            self.calcular_metricas()
        
        resultado = self.resultados.copy()
        
        # Solo artículos con sugerencias
        con_sugerencias = resultado[resultado['CANTIDAD_SUGERIDA'] > 0].copy()
        
        # Prioridad: Crítico > Riesgo > Normal
        prioridad_map = {'🔴 Crítico': 1, '🟡 Riesgo': 2, '🟢 Normal': 3, '⚪ Sobre-stock': 4}
        con_sugerencias['PRIORIDAD'] = con_sugerencias['ESTADO'].map(prioridad_map)
        con_sugerencias = con_sugerencias.sort_values('PRIORIDAD')
        
        costo_total = con_sugerencias['COSTO_SUGERIDO'].sum()
        
        if costo_total <= presupuesto_disponible:
            resultado['CANTIDAD_AJUSTADA'] = resultado['CANTIDAD_SUGERIDA']
            resultado['COSTO_AJUSTADO'] = resultado['COSTO_SUGERIDO']
        else:
            # Ajustar proporcionalmente
            factor = presupuesto_disponible / costo_total
            resultado['CANTIDAD_AJUSTADA'] = (resultado['CANTIDAD_SUGERIDA'] * factor).round(0).astype(int)
            resultado['COSTO_AJUSTADO'] = resultado['CANTIDAD_AJUSTADA'] * resultado['COSTO_USD']
        
        return resultado
    
    def obtener_kpis(self) -> Dict:
        """Calcula KPIs principales del dashboard"""
        if self.resultados is None:
            self.calcular_metricas()
        
        r = self.resultados
        
        # Obtener presupuesto del mes actual
        mes_actual = datetime.now().month
        presupuesto_mes = self.presupuesto[
            self.presupuesto['MES (inventado)'] == mes_actual
        ]['PRESUPUESTO_MENSUAL_USD (inventado)'].values
        presupuesto_mensual = presupuesto_mes[0] if len(presupuesto_mes) > 0 else 50000
        
        kpis = {
            'total_articulos': len(r),
            'criticos': len(r[r['ESTADO'] == '🔴 Crítico']),
            'riesgo': len(r[r['ESTADO'] == '🟡 Riesgo']),
            'normal': len(r[r['ESTADO'] == '🟢 Normal']),
            'sobrestock': len(r[r['ESTADO'] == '⚪ Sobre-stock']),
            'monto_sugerido': r['COSTO_SUGERIDO'].sum(),
            'presupuesto_mensual': presupuesto_mensual,
            'articulos_comprar': len(r[r['CANTIDAD_SUGERIDA'] > 0]),
            'cobertura_promedio': r['COBERTURA_MESES'].mean(),
        }
        
        return kpis
    
    def obtener_distribucion_marca(self) -> pd.DataFrame:
        """Obtiene distribución de estados por marca"""
        if self.resultados is None:
            self.calcular_metricas()
        
        return self.resultados.groupby(['MARCA', 'ESTADO']).size().reset_index(name='CANTIDAD')
    
    def obtener_ventas_historicas(self, articulo: str) -> pd.DataFrame:
        """Obtiene serie histórica de ventas para un artículo"""
        ventas_art = self.ventas[self.ventas['ARTICULO'] == articulo].copy()
        ventas_art['MES'] = ventas_art['FECHA'].dt.to_period('M')
        
        ventas_mensuales = ventas_art.groupby('MES')['CANTIDAD'].sum().reset_index()
        ventas_mensuales['MES'] = ventas_mensuales['MES'].astype(str)
        
        return ventas_mensuales
    
    def obtener_compras_historicas(self, articulo: str) -> pd.DataFrame:
        """Obtiene serie histórica de compras para un artículo"""
        compras_art = self.compras[self.compras['ARTICULO'] == articulo].copy()
        compras_art['MES'] = compras_art['FECHA'].dt.to_period('M')
        
        compras_mensuales = compras_art.groupby('MES')['CANTIDAD_RECIBIDA'].sum().reset_index()
        compras_mensuales['MES'] = compras_mensuales['MES'].astype(str)
        
        return compras_mensuales
