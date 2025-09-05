import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ORDEN CRONOLÓGICO DE LOS MESES (mismo que en app.py)
ORDEN_MESES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']

def ordenar_periodos_cronologicamente(periodos_lista):
    """
    Ordena una lista de períodos según el orden cronológico de los meses.
    Maneja tanto períodos mensuales ('Ene', 'Feb') como bimensuales ('Ene/Feb', 'Mar/Abr').
    """
    if not periodos_lista:
        return []
    
    periodos_ordenados = []
    
    # Para cada mes en el orden cronológico
    for mes in ORDEN_MESES:
        # Buscar períodos que empiecen con este mes
        for periodo in periodos_lista:
            if periodo == mes or (periodo.startswith(mes + '/') if '/' in periodo else False):
                if periodo not in periodos_ordenados:
                    periodos_ordenados.append(periodo)
    
    # Agregar cualquier período que no se haya incluido
    for periodo in periodos_lista:
        if periodo not in periodos_ordenados:
            periodos_ordenados.append(periodo)
    
    return periodos_ordenados

# Funciones para crear gráficos
def grafico_perfil_sexo(df, marca, titulo="Perfil por Sexo"):
    """
    Crea un gráfico circular para la distribución por sexo.
    
    Args:
        df: DataFrame con los datos filtrados
        marca: Marca seleccionada
        titulo: Título del gráfico
    
    Returns:
        Figura de Plotly
    """
    # Filtrar datos
    df_sexo = df[(df['MARCA'] == marca) & (df['VARIABLE'] == 'SEXO')]
    
    if df_sexo.empty:
        return None
    
    # Obtener el N_MARCA (tamaño de la muestra)
    n_marca = df_sexo['N_MARCA'].iloc[0] if 'N_MARCA' in df_sexo.columns else None
    
    # Ordenar por segmento (Hombre, Mujer)
    df_sexo = df_sexo.sort_values('SEGMENTO')
    
    # Crear figura
    fig = px.pie(
        df_sexo, 
        values='PORCENTAJE', 
        names='SEGMENTO',
        title=f"{titulo} - {marca}" + (f" (N={n_marca})" if n_marca else ""),
        color_discrete_sequence=px.colors.sequential.Plasma,
        hole=0.4
    )
    
    # Ajustar diseño
    fig.update_layout(
        plot_bgcolor='rgba(50, 50, 50, 0.1)',  # Fondo gris semitransparente para el área del gráfico
        paper_bgcolor='rgba(70, 70, 70, 0.2)',  # Fondo gris más oscuro semitransparente para el marco
        font=dict(color='white'),
        legend=dict(orientation='h', yanchor='bottom', y=-0.2),
        margin=dict(l=40, r=40, t=50, b=40),  # Márgenes para dar más espacio
        shapes=[
            # Rectángulo semitransparente que cubre todo el gráfico
            dict(
                type="rect",
                xref="paper", yref="paper",
                x0=0, y0=0, x1=1, y1=1,
                line=dict(width=0),
                fillcolor="rgba(50, 50, 70, 0.2)",  # Color gris azulado semitransparente
                layer="below"
            )
        ]
    )
    
    # Añadir etiquetas con porcentajes
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        marker=dict(line=dict(color='#1e1a36', width=2))
    )
    
    return fig

def grafico_perfil_edad(df, marca, titulo="Perfil por Edad"):
    """
    Crea un gráfico de barras para la distribución por edad.
    
    Args:
        df: DataFrame con los datos filtrados
        marca: Marca seleccionada
        titulo: Título del gráfico
    
    Returns:
        Figura de Plotly
    """
    # Filtrar datos
    df_edad = df[(df['MARCA'] == marca) & (df['VARIABLE'] == 'RANGOEDAD')]
    
    if df_edad.empty:
        return None
    
    # Obtener el N_MARCA (tamaño de la muestra)
    n_marca = df_edad['N_MARCA'].iloc[0] if 'N_MARCA' in df_edad.columns else None
    
    # Crear un orden personalizado para los rangos de edad
    orden_edades = ['18-34 años', '35-49 años', '50-65 años']
    df_edad['SEGMENTO'] = pd.Categorical(df_edad['SEGMENTO'], categories=orden_edades, ordered=True)
    df_edad = df_edad.sort_values('SEGMENTO')
    
    # Crear figura
    fig = px.bar(
        df_edad, 
        x='SEGMENTO', 
        y='PORCENTAJE',
        title=f"{titulo} - {marca}" + (f" (N={n_marca})" if n_marca else ""),
        color='SEGMENTO',
        text='PORCENTAJE',
        color_discrete_sequence=px.colors.sequential.Plasma
    )
    
    # Ajustar diseño
    fig.update_layout(
        plot_bgcolor='rgba(50, 50, 50, 0.1)',  # Fondo gris semitransparente para el área del gráfico
        paper_bgcolor='rgba(70, 70, 70, 0.2)',  # Fondo gris más oscuro semitransparente para el marco
        font=dict(color='white'),
        xaxis_title="Rango de Edad",
        yaxis_title="Porcentaje (%)",
        legend_title_text="Rango",
        showlegend=False,
        yaxis=dict(range=[0, 100]),
        margin=dict(l=40, r=40, t=50, b=40),  # Márgenes para dar más espacio
        shapes=[
            # Rectángulo semitransparente que cubre todo el gráfico
            dict(
                type="rect",
                xref="paper", yref="paper",
                x0=0, y0=0, x1=1, y1=1,
                line=dict(width=0),
                fillcolor="rgba(50, 50, 70, 0.2)",  # Color gris azulado semitransparente
                layer="below"
            )
        ]
    )
    
    # Formatear texto de porcentaje
    fig.update_traces(
        texttemplate='%{y:.1f}%',
        textposition='outside'
    )
    
    return fig

def grafico_perfil_gse(df, marca, titulo="Perfil por GSE"):
    """
    Crea un gráfico de barras para la distribución por grupo socioeconómico.
    
    Args:
        df: DataFrame con los datos filtrados
        marca: Marca seleccionada
        titulo: Título del gráfico
    
    Returns:
        Figura de Plotly
    """
    # Filtrar datos
    df_gse = df[(df['MARCA'] == marca) & (df['VARIABLE'] == 'NSEXESOMAR_COD')]
    
    if df_gse.empty:
        return None
    
    # Obtener el N_MARCA (tamaño de la muestra)
    n_marca = df_gse['N_MARCA'].iloc[0] if 'N_MARCA' in df_gse.columns else None
    
    # Crear un orden personalizado para GSE
    orden_gse = ['C1', 'C2', 'C3']
    df_gse['SEGMENTO'] = pd.Categorical(df_gse['SEGMENTO'], categories=orden_gse, ordered=True)
    df_gse = df_gse.sort_values('SEGMENTO')
    
    # Crear figura
    fig = px.bar(
        df_gse, 
        x='SEGMENTO', 
        y='PORCENTAJE',
        title=f"{titulo} - {marca}" + (f" (N={n_marca})" if n_marca else ""),
        color='SEGMENTO',
        text='PORCENTAJE',
        color_discrete_sequence=px.colors.sequential.Plasma
    )
    
    # Ajustar diseño
    fig.update_layout(
        plot_bgcolor='rgba(50, 50, 50, 0.1)',  # Fondo gris semitransparente para el área del gráfico
        paper_bgcolor='rgba(70, 70, 70, 0.2)',  # Fondo gris más oscuro semitransparente para el marco
        font=dict(color='white'),
        xaxis_title="Grupo Socioeconómico",
        yaxis_title="Porcentaje (%)",
        legend_title_text="GSE",
        showlegend=False,
        yaxis=dict(range=[0, 100]),
        margin=dict(l=40, r=40, t=50, b=40),  # Márgenes para dar más espacio
        shapes=[
            # Rectángulo semitransparente que cubre todo el gráfico
            dict(
                type="rect",
                xref="paper", yref="paper",
                x0=0, y0=0, x1=1, y1=1,
                line=dict(width=0),
                fillcolor="rgba(50, 50, 70, 0.2)",  # Color gris azulado semitransparente
                layer="below"
            )
        ]
    )
    
    # Formatear texto de porcentaje
    fig.update_traces(
        texttemplate='%{y:.1f}%',
        textposition='outside'
    )
    
    return fig

def grafico_perfil_zona_rm(df, marca, titulo="Perfil por Zona RM"):
    """
    Crea un gráfico de barras para la distribución por zona de la RM.
    
    Args:
        df: DataFrame con los datos filtrados
        marca: Marca seleccionada
        titulo: Título del gráfico
    
    Returns:
        Figura de Plotly
    """
    # Filtrar datos
    df_zona_rm = df[(df['MARCA'] == marca) & (df['VARIABLE'] == 'ZONA_RM')]
    
    if df_zona_rm.empty:
        return None
    
    # Obtener el N_MARCA (tamaño de la muestra)
    n_marca = df_zona_rm['N_MARCA'].iloc[0] if 'N_MARCA' in df_zona_rm.columns else None
    
    # Ordenar por porcentaje descendente para mejor visualización
    df_zona_rm = df_zona_rm.sort_values('PORCENTAJE', ascending=False)
    
    # Crear figura
    fig = px.bar(
        df_zona_rm, 
        x='SEGMENTO', 
        y='PORCENTAJE',
        title=f"{titulo} - {marca}" + (f" (N={n_marca})" if n_marca else ""),
        color='SEGMENTO',
        text='PORCENTAJE',
        color_discrete_sequence=px.colors.sequential.Plasma
    )
    
    # Ajustar diseño
    fig.update_layout(
        plot_bgcolor='rgba(50, 50, 50, 0.1)',  # Fondo gris semitransparente para el área del gráfico
        paper_bgcolor='rgba(70, 70, 70, 0.2)',  # Fondo gris más oscuro semitransparente para el marco
        font=dict(color='white'),
        xaxis_title="Zona RM",
        yaxis_title="Porcentaje (%)",
        legend_title_text="Zona",
        xaxis_tickangle=-45,
        showlegend=False,
        yaxis=dict(range=[0, 100]),
        margin=dict(l=40, r=40, t=50, b=40),  # Márgenes para dar más espacio
        shapes=[
            # Rectángulo semitransparente que cubre todo el gráfico
            dict(
                type="rect",
                xref="paper", yref="paper",
                x0=0, y0=0, x1=1, y1=1,
                line=dict(width=0),
                fillcolor="rgba(50, 50, 70, 0.2)",  # Color gris azulado semitransparente
                layer="below"
            )
        ]
    )
    
    # Formatear texto de porcentaje
    fig.update_traces(
        texttemplate='%{y:.1f}%',
        textposition='outside'
    )
    
    return fig

def grafico_perfil_zona2(df, marca, titulo="Perfil por Zona"):
    """
    Crea un gráfico circular para la distribución por zona (RM vs Regiones).
    
    Args:
        df: DataFrame con los datos filtrados
        marca: Marca seleccionada
        titulo: Título del gráfico
    
    Returns:
        Figura de Plotly
    """
    # Filtrar datos
    df_zona2 = df[(df['MARCA'] == marca) & (df['VARIABLE'] == 'ZONA2')]
    
    if df_zona2.empty:
        return None
    
    # Obtener el N_MARCA (tamaño de la muestra)
    n_marca = df_zona2['N_MARCA'].iloc[0] if 'N_MARCA' in df_zona2.columns else None
    
    # Crear figura
    fig = px.pie(
        df_zona2, 
        values='PORCENTAJE', 
        names='SEGMENTO',
        title=f"{titulo} - {marca}" + (f" (N={n_marca})" if n_marca else ""),
        color_discrete_sequence=px.colors.sequential.Plasma,
        hole=0.4
    )
    
    # Ajustar diseño
    fig.update_layout(
        plot_bgcolor='rgba(50, 50, 50, 0.1)',  # Fondo gris semitransparente para el área del gráfico
        paper_bgcolor='rgba(70, 70, 70, 0.2)',  # Fondo gris más oscuro semitransparente para el marco
        font=dict(color='white'),
        legend=dict(orientation='h', yanchor='bottom', y=-0.2),
        margin=dict(l=40, r=40, t=50, b=40),  # Márgenes para dar más espacio
        shapes=[
            # Rectángulo semitransparente que cubre todo el gráfico
            dict(
                type="rect",
                xref="paper", yref="paper",
                x0=0, y0=0, x1=1, y1=1,
                line=dict(width=0),
                fillcolor="rgba(50, 50, 70, 0.2)",  # Color gris azulado semitransparente
                layer="below"
            )
        ]
    )
    
    # Añadir etiquetas con porcentajes
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        marker=dict(line=dict(color='#1e1a36', width=2))
    )
    
    return fig

def grafico_perfil_regiones(df, marca, titulo="Perfil por Ciudades"):
    """
    Crea un gráfico de barras para la distribución por regiones.
    
    Args:
        df: DataFrame con los datos filtrados
        marca: Marca seleccionada
        titulo: Título del gráfico
    
    Returns:
        Figura de Plotly
    """
    # Filtrar datos
    df_regiones = df[(df['MARCA'] == marca) & (df['VARIABLE'] == 'ZONA_REGIONES')]
    
    if df_regiones.empty:
        return None
    
    # Obtener el N_MARCA (tamaño de la muestra)
    n_marca = df_regiones['N_MARCA'].iloc[0] if 'N_MARCA' in df_regiones.columns else None
    
    # Filtrar regiones con porcentaje mayor a cero para mejor visualización
    df_regiones = df_regiones[df_regiones['PORCENTAJE'] > 0]
    
    # Ordenar por porcentaje descendente
    df_regiones = df_regiones.sort_values('PORCENTAJE', ascending=False)
    
    # Crear figura
    fig = px.bar(
        df_regiones, 
        x='SEGMENTO', 
        y='PORCENTAJE',
        title=f"{titulo} - {marca}" + (f" (N={n_marca})" if n_marca else ""),
        color='SEGMENTO',
        text='PORCENTAJE',
        color_discrete_sequence=px.colors.sequential.Plasma
    )
    
    # Ajustar diseño
    fig.update_layout(
        plot_bgcolor='rgba(50, 50, 50, 0.1)',  # Fondo gris semitransparente para el área del gráfico
        paper_bgcolor='rgba(70, 70, 70, 0.2)',  # Fondo gris más oscuro semitransparente para el marco
        font=dict(color='white'),
        xaxis_title="Región",
        yaxis_title="Porcentaje (%)",
        legend_title_text="Región",
        xaxis_tickangle=-45,
        showlegend=False,
        yaxis=dict(range=[0, 100]),
        margin=dict(l=40, r=40, t=50, b=40),  # Márgenes para dar más espacio
        shapes=[
            # Rectángulo semitransparente que cubre todo el gráfico
            dict(
                type="rect",
                xref="paper", yref="paper",
                x0=0, y0=0, x1=1, y1=1,
                line=dict(width=0),
                fillcolor="rgba(50, 50, 70, 0.2)",  # Color gris azulado semitransparente
                layer="below"
            )
        ]
    )
    
    # Formatear texto de porcentaje
    fig.update_traces(
        texttemplate='%{y:.1f}%',
        textposition='outside'
    )
    
    return fig

def mostrar_perfil_demografico_completo(df, marca="Cenco Malls", tipo_periodo="Mensual", periodo_especifico=None):
    """
    Muestra todos los gráficos demográficos para una marca, tipo de período y período específico.
    
    Args:
        df: DataFrame con los datos demográficos
        marca: Marca seleccionada
        tipo_periodo: Tipo de período ("Mensual" o "Bimensual")
        periodo_especifico: Período específico (mes o bimestre)
    """
    # Filtrar por período específico si se proporciona
    if periodo_especifico and 'PERIODO' in df.columns:
        df = df[df['PERIODO'] == periodo_especifico]
        if df.empty:
            st.warning(f"No hay datos para el período {periodo_especifico}")
            return
    
    # Crear columnas para mostrar gráficos en pares
    col1, col2 = st.columns(2)
    
    # Gráfico de sexo y edad
    with col1:
        fig_sexo = grafico_perfil_sexo(df, marca)
        if fig_sexo:
            st.plotly_chart(fig_sexo, use_container_width=True)
        else:
            st.warning(f"No hay datos de sexo para {marca}")
    
    with col2:
        fig_edad = grafico_perfil_edad(df, marca)
        if fig_edad:
            st.plotly_chart(fig_edad, use_container_width=True)
        else:
            st.warning(f"No hay datos de edad para {marca}")
    
    # Gráfico de GSE y zona RM
    col3, col4 = st.columns(2)
    
    with col3:
        fig_gse = grafico_perfil_gse(df, marca)
        if fig_gse:
            st.plotly_chart(fig_gse, use_container_width=True)
        else:
            st.warning(f"No hay datos de GSE para {marca}")
    
    with col4:
        fig_zona2 = grafico_perfil_zona2(df, marca, "Perfil RM vs Regiones")
        if fig_zona2:
            st.plotly_chart(fig_zona2, use_container_width=True)
        else:
            st.warning(f"No hay datos de RM vs Regiones para {marca}")
    # Gráfico de RM vs Regiones y de regiones detalladas
    col5, col6 = st.columns(2)
    
    with col5:
        fig_zona_rm = grafico_perfil_zona_rm(df, marca)
        if fig_zona_rm:
            st.plotly_chart(fig_zona_rm, use_container_width=True)
        else:
            st.warning(f"No hay datos de zonas RM para {marca}")
    
    with col6:
        fig_regiones = grafico_perfil_regiones(df, marca)
        if fig_regiones:
            st.plotly_chart(fig_regiones, use_container_width=True)
        else:
            st.warning(f"No hay datos de regiones para {marca}")

# Funciones auxiliares 
def obtener_periodos_disponibles(df):
    """
    Obtiene los tipos de período disponibles en el DataFrame.
    
    Args:
        df: DataFrame con los datos
    
    Returns:
        Lista de tipos de período disponibles
    """
    if df is not None and 'TIPO_MES' in df.columns:
        return sorted(df['TIPO_MES'].unique())
    else:
        # Valores por defecto en caso de no encontrar datos
        return ["Mensual", "Bimensual"]

def obtener_periodos_especificos(df, tipo_periodo="Mensual"):
    """
    Obtiene los períodos específicos disponibles para un tipo de período - CON ORDEN CRONOLÓGICO.
    
    Args:
        df: DataFrame con los datos
        tipo_periodo: Tipo de período ("Mensual" o "Bimensual")
    
    Returns:
        Lista de períodos específicos disponibles ORDENADOS CRONOLÓGICAMENTE
    """
    if df is not None and 'PERIODO' in df.columns:
        df_filtrado = df
        if 'TIPO_MES' in df.columns:
            df_filtrado = df[df['TIPO_MES'] == tipo_periodo]
        # Obtener períodos únicos del dataframe
        periodos_raw = sorted(df_filtrado['PERIODO'].unique())
        # APLICAR ORDEN CRONOLÓGICO
        periodos = ordenar_periodos_cronologicamente(periodos_raw)
        return periodos
    else:
        # Valores por defecto en caso de no encontrar datos
        if tipo_periodo == "Mensual":
            return ["Ene", "Feb", "Mar", "Abr", "May", "Jun"]
        else:
            return ["Ene-Feb", "Mar-Abr", "May-Jun"]

def obtener_marcas_disponibles(df, tipo_periodo="Mensual", periodo_especifico=None):
    """
    Obtiene las marcas disponibles para un tipo de período y período específico.
    
    Args:
        df: DataFrame con los datos
        tipo_periodo: Tipo de período ("Mensual" o "Bimensual")
        periodo_especifico: Período específico (mes o bimestre)
    
    Returns:
        Lista de marcas disponibles
    """
    if df is not None:
        # Filtrar por tipo de período si está especificado
        df_filtrado = df
        if 'TIPO_MES' in df.columns:
            df_filtrado = df[df['TIPO_MES'] == tipo_periodo]
        
        # Filtrar por período específico si está especificado
        if periodo_especifico and 'PERIODO' in df.columns:
            df_filtrado = df_filtrado[df_filtrado['PERIODO'] == periodo_especifico]
        
        if not df_filtrado.empty and 'MARCA' in df_filtrado.columns:
            return sorted(df_filtrado['MARCA'].unique())
    
    # Valores predeterminados en caso de que no se puedan cargar los datos
    return ["Cenco Malls", "Mallplaza", "Mall Arauco", "Mall Vivo", "Otros"]

# Funciones para la sección "Gráfico por Marcas"
def obtener_tipos_periodos_graficos(df):
    """
    Obtiene los tipos de períodos disponibles dinámicamente desde los datos
    
    Args:
        df: DataFrame con los datos
        
    Returns:
        Lista de tipos de periodos disponibles
    """
    # Verificar si tenemos un dataframe válido
    if df is None or df.empty:
        return []
    
    # Si hay una columna TIPO_MES, extraer sus valores únicos
    if 'TIPO_MES' in df.columns:
        # Convertir a strings y filtrar nulos
        tipos = [str(tipo) for tipo in df['TIPO_MES'].dropna().unique() if tipo is not None]
        
        # Asegurarse de que 'Bimensual' y 'Mensual' estén incluidos si hay datos que lo sugieran
        if 'MES_MED' in df.columns:
            meses = df['MES_MED'].dropna().astype(str)
            
            # Detectar formatos bimensuales (con /)
            if meses.str.contains('/').any() and 'Bimensual' not in tipos:
                tipos.append('Bimensual')
                
            # Detectar formatos mensuales (sin /)
            if (~meses.str.contains('/')).any() and 'Mensual' not in tipos:
                tipos.append('Mensual')
        
        return sorted(tipos)
    
    # Si no hay columna TIPO_MES pero hay MES_MED, inferir los tipos
    elif 'MES_MED' in df.columns:
        meses = df['MES_MED'].dropna().astype(str)
        tipos = set()
        
        # Detectar patrones en los valores de MES_MED
        if meses.str.contains('/').any() or meses.str.contains('-').any():
            tipos.add("Bimensual")
        if (~meses.str.contains('/')).any() and (~meses.str.contains('-')).any():
            tipos.add("Mensual")
            
        return sorted(list(tipos))
    
    return []  # Si no hay información suficiente, retornar lista vacía

def obtener_periodos_especificos_graficos(df, tipo_periodo=None):
    """
    Obtiene los períodos específicos disponibles - CON ORDEN CRONOLÓGICO
    
    Args:
        df: DataFrame con los datos
        tipo_periodo: Tipo de período opcional para filtrar
        
    Returns:
        Lista de períodos específicos disponibles ORDENADOS CRONOLÓGICAMENTE
    """
    if df is not None and 'MES_MED' in df.columns:
        df_filtrado = df.copy()
        
        if tipo_periodo and 'TIPO_MES' in df.columns:
            # Filtrar primero valores nulos de TIPO_MES
            df_filtrado = df_filtrado.dropna(subset=['TIPO_MES'])
            # Asegurarse de comparar strings con strings
            df_filtrado = df_filtrado[df_filtrado['TIPO_MES'].astype(str) == str(tipo_periodo)]
            
        # Obtener períodos únicos
        periodos_raw = [str(periodo) for periodo in df_filtrado['MES_MED'].dropna().unique()]
        periodos_sin_orden = sorted(periodos_raw)
        # APLICAR ORDEN CRONOLÓGICO
        periodos = ordenar_periodos_cronologicamente(periodos_sin_orden)
        return periodos
    
    return []  # Retornar lista vacía, la interfaz manejará este caso

def obtener_preguntas_disponibles(df, tipo_periodo=None, periodo_especifico=None):
    """
    Obtiene las preguntas disponibles filtrando por tipo y período si se proporcionan
    
    Args:
        df: DataFrame con los datos
        tipo_periodo: Tipo de período opcional para filtrar
        periodo_especifico: Período específico opcional para filtrar
        
    Returns:
        Lista de preguntas disponibles
    """
    if df is not None and 'PREGUNTA' in df.columns:
        # Crear una copia para no afectar el DataFrame original
        df_filtrado = df.copy()
        
        # Caso especial para U2M en datos bimensuales:
        # Si estamos filtrando por 'Bimensual' y hay datos de U2M, asegurarnos que tengan TIPO_MES
        if tipo_periodo == 'Bimensual' and 'TIPO_MES' in df.columns:
            mask_u2m = df_filtrado['PREGUNTA'] == 'U2M'
            if mask_u2m.any() and df_filtrado[mask_u2m]['MES_MED'].str.contains('/', na=False).any():
                df_filtrado.loc[mask_u2m, 'TIPO_MES'] = 'Bimensual'
        
        # Construir filtro dinámicamente
        if tipo_periodo and 'TIPO_MES' in df_filtrado.columns:
            df_filtrado = df_filtrado.dropna(subset=['TIPO_MES'])
            df_filtrado = df_filtrado[df_filtrado['TIPO_MES'].astype(str) == str(tipo_periodo)]
            
        if periodo_especifico and 'MES_MED' in df_filtrado.columns:
            df_filtrado = df_filtrado.dropna(subset=['MES_MED'])
            df_filtrado = df_filtrado[df_filtrado['MES_MED'].astype(str) == str(periodo_especifico)]
        
        # Asegurarse de manejar valores None y convertir a strings
        preguntas = [str(pregunta) for pregunta in df_filtrado['PREGUNTA'].dropna().unique()]
        return sorted(preguntas)
    
    return []  # Retornar lista vacía, la interfaz manejará este caso

def obtener_tipos_segmentos(df, tipo_periodo=None, periodo_especifico=None, pregunta=None):
    """
    Obtiene los tipos de segmentos disponibles filtrando por los criterios proporcionados
    
    Args:
        df: DataFrame con los datos
        tipo_periodo: Tipo de período opcional para filtrar
        periodo_especifico: Período específico opcional para filtrar
        pregunta: Pregunta opcional para filtrar
        
    Returns:
        Lista de tipos de segmentos disponibles con nombres estéticos
    """
    if df is not None and 'TIPO_SEGMENTO' in df.columns:
        # Construir filtro dinámicamente
        df_filtrado = df.copy()
        
        if tipo_periodo and 'TIPO_MES' in df.columns:
            df_filtrado = df_filtrado.dropna(subset=['TIPO_MES'])
            df_filtrado = df_filtrado[df_filtrado['TIPO_MES'].astype(str) == str(tipo_periodo)]
            
        if periodo_especifico and 'MES_MED' in df.columns:
            df_filtrado = df_filtrado.dropna(subset=['MES_MED'])
            df_filtrado = df_filtrado[df_filtrado['MES_MED'].astype(str) == str(periodo_especifico)]
            
        if pregunta and 'PREGUNTA' in df.columns:
            df_filtrado = df_filtrado.dropna(subset=['PREGUNTA'])
            df_filtrado = df_filtrado[df_filtrado['PREGUNTA'].astype(str) == str(pregunta)]
        
        # Convertir valores a string y filtrar None
        tipos_segmento_orig = [str(tipo) for tipo in df_filtrado['TIPO_SEGMENTO'].dropna().unique()]
        
        # Mapeo de nombres originales a nombres estéticos
        mapeo_nombres = {
            'ZONA2': 'ZONA: RM vs Regiones',
            'ZONA_RM': 'Zona Metropolitana',
            'ZONA_REGIONES': 'Zonas Ciudades',
            'Total': 'Total'
        }
        
        # Aplicar el mapeo manteniendo los valores originales en el DataFrame
        tipos_segmento = []
        for tipo in tipos_segmento_orig:
            if tipo in mapeo_nombres:
                tipos_segmento.append(mapeo_nombres[tipo])
            else:
                tipos_segmento.append(tipo)  # Mantener el valor original si no está en el mapeo
        
        tipos_segmento = sorted(tipos_segmento)
        
        # Priorizar 'Total' si existe
        if 'Total' in tipos_segmento:
            tipos_segmento.remove('Total')
            tipos_segmento = ['Total'] + tipos_segmento
            
        return tipos_segmento
    
    return []  # Retornar lista vacía, la interfaz manejará este caso

def obtener_segmentos(df, tipo_periodo=None, periodo_especifico=None, pregunta=None, tipo_segmento=None):
    """
    Obtiene los segmentos disponibles dentro de un tipo de segmento
    
    Args:
        df: DataFrame con los datos
        tipo_periodo: Tipo de período opcional para filtrar
        periodo_especifico: Período específico opcional para filtrar
        pregunta: Pregunta opcional para filtrar
        tipo_segmento: Tipo de segmento estético para filtrar
        
    Returns:
        Lista de segmentos disponibles
    """
    if df is not None and 'SEGMENTO' in df.columns:
        # Mapeo inverso para convertir de nombres estéticos a valores originales
        mapeo_inverso = {
            'ZONA: RM vs Regiones': 'ZONA2',
            'Zona Metropolitana': 'ZONA_RM',
            'Zonas Ciudades': 'ZONA_REGIONES',
            'Total': 'Total'
        }
        
        # Convertir el tipo_segmento estético al valor original
        tipo_segmento_original = tipo_segmento
        if tipo_segmento in mapeo_inverso:
            tipo_segmento_original = mapeo_inverso[tipo_segmento]
        
        # Construir filtro dinámicamente
        df_filtrado = df.copy()
        
        if tipo_periodo and 'TIPO_MES' in df.columns:
            df_filtrado = df_filtrado.dropna(subset=['TIPO_MES'])
            df_filtrado = df_filtrado[df_filtrado['TIPO_MES'].astype(str) == str(tipo_periodo)]
            
        if periodo_especifico and 'MES_MED' in df.columns:
            df_filtrado = df_filtrado.dropna(subset=['MES_MED'])
            df_filtrado = df_filtrado[df_filtrado['MES_MED'].astype(str) == str(periodo_especifico)]
            
        if pregunta and 'PREGUNTA' in df.columns:
            df_filtrado = df_filtrado.dropna(subset=['PREGUNTA'])
            df_filtrado = df_filtrado[df_filtrado['PREGUNTA'].astype(str) == str(pregunta)]
            
        if tipo_segmento_original and 'TIPO_SEGMENTO' in df.columns:
            df_filtrado = df_filtrado.dropna(subset=['TIPO_SEGMENTO'])
            df_filtrado = df_filtrado[df_filtrado['TIPO_SEGMENTO'].astype(str) == str(tipo_segmento_original)]
        
        # Convertir a string y filtrar None
        segmentos = [str(segmento) for segmento in df_filtrado['SEGMENTO'].dropna().unique()]
        return sorted(segmentos)
    
    return []  # Retornar lista vacía, la interfaz manejará este caso

def grafico_por_marcas(df, tipo_periodo=None, periodo_especifico=None, pregunta=None, tipo_segmento=None):
    """
    Crea un gráfico de barras agrupadas por marcas adaptándose dinámicamente a los datos disponibles
    
    Args:
        df: DataFrame con los datos
        tipo_periodo: Tipo de período opcional para filtrar
        periodo_especifico: Período específico opcional para filtrar
        pregunta: Pregunta opcional para filtrar
        tipo_segmento: Tipo de segmento estético opcional para filtrar
        
    Returns:
        Figura de Plotly
    """
    # Verificar que tenemos las columnas mínimas necesarias
    columnas_requeridas = ['MARCA', 'FREC_PONDERADO', 'SEGMENTO']
    columnas_faltantes = [col for col in columnas_requeridas if col not in df.columns]
    
    if columnas_faltantes:
        return None  # No podemos crear el gráfico sin estas columnas
    
    # Mapeo inverso para convertir de nombres estéticos a valores originales
    mapeo_inverso = {
        'ZONA: RM vs Regiones': 'ZONA2',
        'Zona Metropolitana': 'ZONA_RM',
        'Zonas Ciudades': 'ZONA_REGIONES',
        'Total': 'Total'
    }
    
    # Convertir el tipo_segmento estético al valor original
    tipo_segmento_original = tipo_segmento
    if tipo_segmento in mapeo_inverso:
        tipo_segmento_original = mapeo_inverso[tipo_segmento]
    
    # Construir filtro dinámicamente
    df_filtrado = df.copy()
    
    if tipo_periodo and 'TIPO_MES' in df.columns:
        df_filtrado = df_filtrado.dropna(subset=['TIPO_MES'])
        df_filtrado = df_filtrado[df_filtrado['TIPO_MES'].astype(str) == str(tipo_periodo)]
        
    if periodo_especifico and 'MES_MED' in df.columns:
        df_filtrado = df_filtrado.dropna(subset=['MES_MED'])
        df_filtrado = df_filtrado[df_filtrado['MES_MED'].astype(str) == str(periodo_especifico)]
        
    if pregunta and 'PREGUNTA' in df.columns:
        df_filtrado = df_filtrado.dropna(subset=['PREGUNTA'])
        df_filtrado = df_filtrado[df_filtrado['PREGUNTA'].astype(str) == str(pregunta)]
        
    if tipo_segmento_original and 'TIPO_SEGMENTO' in df.columns:
        df_filtrado = df_filtrado.dropna(subset=['TIPO_SEGMENTO'])
        df_filtrado = df_filtrado[df_filtrado['TIPO_SEGMENTO'].astype(str) == str(tipo_segmento_original)]
    
    if df_filtrado.empty:
        return None
    
    # Asegurarse de que FREC_PONDERADO sea numérico
    try:
        df_filtrado['FREC_PONDERADO'] = pd.to_numeric(df_filtrado['FREC_PONDERADO'], errors='coerce')
        df_filtrado = df_filtrado.dropna(subset=['FREC_PONDERADO'])  # Eliminar filas donde FREC_PONDERADO no sea numérico
    except:
        # Si no se puede convertir, intentar continuar con los datos que tenemos
        pass
    
    # Ordenar los datos: primero por SEGMENTO, luego por FREC_PONDERADO descendente
    try:
        df_ordenado = df_filtrado.sort_values(['SEGMENTO', 'FREC_PONDERADO'], ascending=[True, False])
    except:
        # Si hay un error al ordenar, usar el DataFrame sin ordenar
        df_ordenado = df_filtrado
    
    # Obtener las marcas top por frecuencia ponderada media (dinámicamente basado en los datos)
    try:
        max_marcas_a_mostrar = min(10, len(df_filtrado['MARCA'].unique()))  # Limitar a 10 o el total disponible
        
        # Obtener las marcas principales
        marcas_top = df_filtrado.groupby('MARCA')['FREC_PONDERADO'].mean().sort_values(ascending=False).head(max_marcas_a_mostrar).index.tolist()
        df_top = df_ordenado[df_ordenado['MARCA'].isin(marcas_top)]
    except:
        # Si hay un error, usar todas las marcas
        df_top = df_ordenado
    
    # Obtener el tamaño muestral (N) del segmento una sola vez
    n_segmento = None
    if 'N' in df_filtrado.columns and not df_filtrado.empty:
        n_segmento = df_filtrado['N'].iloc[0]
    elif 'N_MARCA' in df_filtrado.columns and not df_filtrado.empty:
        n_segmento = df_filtrado['N_MARCA'].iloc[0]
    
    # Agregar anotación sobre el tamaño muestral del segmento
    n_text = ""
    if n_segmento:
        n_text = f"<br>N segmento: {n_segmento}"
    
    # Construir título dinámicamente
    titulo = ""
    if pregunta:
        titulo += f"{pregunta}"
    if periodo_especifico:
        titulo += f" - {periodo_especifico}"
    if tipo_periodo:
        titulo += f" ({tipo_periodo})"
    
    # Crear figura con Plotly
    try:
        fig = px.bar(
            df_top,
            x='MARCA',
            y='FREC_PONDERADO',
            color='SEGMENTO',
            barmode='group',
            text='FREC_PONDERADO',
            title=titulo + n_text,
            labels={
                'MARCA': 'Marca',
                'FREC_PONDERADO': 'Frecuencia Ponderada (%)',
                'SEGMENTO': 'Segmento'
            },
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        
        # Calcular el máximo valor para el eje Y
        max_value = 100
        try:
            max_value = max(100, df_top['FREC_PONDERADO'].max() * 1.1)
        except:
            pass
        
        # Ajustar diseño
        fig.update_layout(
            plot_bgcolor='rgba(50, 50, 50, 0.1)',  
            paper_bgcolor='rgba(70, 70, 70, 0.2)',  
            font=dict(color='white'),
            legend_title_text="Segmento",
            xaxis_tickangle=-45,
            yaxis=dict(range=[0, max_value]),  # Escala automática o 100
            margin=dict(l=40, r=40, t=100, b=80),  # Aumentar el margen superior para título con N
            shapes=[
                dict(
                    type="rect",
                    xref="paper", yref="paper",
                    x0=0, y0=0, x1=1, y1=1,
                    line=dict(width=0),
                    fillcolor="rgba(50, 50, 70, 0.2)",
                    layer="below"
                )
            ]
        )
        
        # Formatear texto de porcentaje
        fig.update_traces(
            texttemplate='%{y:.1f}%',
            textposition='outside'
        )
        
        return fig
    except Exception as e:
        print(f"Error al crear gráfico: {e}")
        return None

# Funciones para el gráfico evolutivo de marca
def obtener_todos_periodos(dfs):
    """
    Obtiene todos los períodos disponibles de todos los DataFrames proporcionados - CON ORDEN CRONOLÓGICO.
    
    Args:
        dfs: Lista de DataFrames con datos
        
    Returns:
        Lista ordenada cronológicamente de todos los períodos únicos
    """
    periodos = set()
    
    for df in dfs:
        if df is not None and 'MES_MED' in df.columns:
            periodos.update(df['MES_MED'].dropna().astype(str).unique())
    
    periodos_sin_orden = sorted(list(periodos))
    # APLICAR ORDEN CRONOLÓGICO
    periodos_ordenados = ordenar_periodos_cronologicamente(periodos_sin_orden)
    return periodos_ordenados

def obtener_marcas_para_evolucion(dfs):
    """
    Obtiene la lista de todas las marcas disponibles en los DataFrames.
    
    Args:
        dfs: Lista de DataFrames con datos
        
    Returns:
        Lista ordenada de todas las marcas únicas
    """
    marcas = set()
    
    for df in dfs:
        if df is not None and 'MARCA' in df.columns:
            marcas.update(df['MARCA'].dropna().astype(str).unique())
    
    return sorted(list(marcas))

def grafico_evolucion_marcas(dfs, tipo_periodo, pregunta, tipo_segmento, segmento, marcas_seleccionadas):
    """
    Crea un gráfico de evolución temporal para las marcas seleccionadas.
    
    Args:
        dfs: Lista de DataFrames con datos
        tipo_periodo: Tipo de período para filtrar ('Mensual' o 'Bimensual')
        pregunta: Pregunta para filtrar
        tipo_segmento: Tipo de segmento estético para filtrar
        segmento: Segmento específico para filtrar
        marcas_seleccionadas: Lista de marcas para incluir en el gráfico
        
    Returns:
        Figura de Plotly con el gráfico de evolución
    """
    # Mapeo inverso para convertir de nombres estéticos a valores originales
    mapeo_inverso = {
        'ZONA: RM vs Regiones': 'ZONA2',
        'Zona Metropolitana': 'ZONA_RM',
        'Zonas Ciudades': 'ZONA_REGIONES',
        'Total': 'Total'
    }
    
    # Convertir el tipo_segmento estético al valor original
    tipo_segmento_original = tipo_segmento
    if tipo_segmento in mapeo_inverso:
        tipo_segmento_original = mapeo_inverso[tipo_segmento]
    
    # Combinar todos los DataFrames relevantes
    df_combinado = pd.DataFrame()
    
    for df in dfs:
        if df is not None and 'PREGUNTA' in df.columns and 'MES_MED' in df.columns:
            # Filtrar por tipo de período
            if 'TIPO_MES' in df.columns:
                df_filtrado = df[df['TIPO_MES'].astype(str) == str(tipo_periodo)]
            else:
                df_filtrado = df
                
            # Filtrar por pregunta
            if 'PREGUNTA' in df_filtrado.columns:
                df_filtrado = df_filtrado[df_filtrado['PREGUNTA'].astype(str) == str(pregunta)]
                
            # Filtrar por tipo de segmento y segmento
            if tipo_segmento_original != 'Total':
                if 'TIPO_SEGMENTO' in df_filtrado.columns:
                    df_filtrado = df_filtrado[df_filtrado['TIPO_SEGMENTO'].astype(str) == str(tipo_segmento_original)]
                    
                if 'SEGMENTO' in df_filtrado.columns:
                    df_filtrado = df_filtrado[df_filtrado['SEGMENTO'].astype(str) == str(segmento)]
            else:
                # Para 'Total', buscar explícitamente filas donde SEGMENTO sea 'Total'
                if 'SEGMENTO' in df_filtrado.columns:
                    df_filtrado = df_filtrado[df_filtrado['SEGMENTO'].astype(str) == 'Total']
            
            # Combinar con el DataFrame principal
            df_combinado = pd.concat([df_combinado, df_filtrado], ignore_index=True)
    
    # Verificar que tengamos datos después de filtrar
    if df_combinado.empty:
        return None
    
    # Verificar que tengamos las columnas necesarias
    columnas_requeridas = ['MARCA', 'FREC_PONDERADO', 'MES_MED']
    if not all(col in df_combinado.columns for col in columnas_requeridas):
        return None
    
    # Filtrar solo para las marcas seleccionadas
    df_combinado = df_combinado[df_combinado['MARCA'].isin(marcas_seleccionadas)]
    
    # Asegurarse de que FREC_PONDERADO sea numérico
    df_combinado['FREC_PONDERADO'] = pd.to_numeric(df_combinado['FREC_PONDERADO'], errors='coerce')
    df_combinado = df_combinado.dropna(subset=['FREC_PONDERADO'])
    
    # Obtener todos los períodos únicos y aplicar orden cronológico
    todos_periodos_raw = sorted(df_combinado['MES_MED'].unique())
    todos_periodos = ordenar_periodos_cronologicamente(todos_periodos_raw)
    
    # Tomar los últimos 10 períodos (o menos si no hay suficientes)
    ultimos_periodos = todos_periodos[-10:] if len(todos_periodos) > 10 else todos_periodos
    
    # Filtrar para mostrar solo los últimos 10 períodos
    df_combinado = df_combinado[df_combinado['MES_MED'].isin(ultimos_periodos)]
    
    # Crear un mapeo para ordenar el eje X según el orden cronológico
    orden_x = {periodo: i for i, periodo in enumerate(ultimos_periodos)}
    df_combinado['orden_x'] = df_combinado['MES_MED'].map(orden_x)
    
    # Ordenar el DataFrame por orden cronológico y marca
    df_combinado = df_combinado.sort_values(['orden_x', 'MARCA'])
    
    # Obtener el tamaño muestral (N) para cada período (no por marca)
    n_values = {}
    if 'N' in df_combinado.columns:
        for periodo in ultimos_periodos:
            periodo_data = df_combinado[df_combinado['MES_MED'] == periodo]
            if not periodo_data.empty and not periodo_data['N'].dropna().empty:
                n_values[periodo] = periodo_data['N'].iloc[0]
    elif 'N_MARCA' in df_combinado.columns:
        for periodo in ultimos_periodos:
            periodo_data = df_combinado[df_combinado['MES_MED'] == periodo]
            if not periodo_data.empty and not periodo_data['N_MARCA'].dropna().empty:
                n_values[periodo] = periodo_data['N_MARCA'].iloc[0]
    
    # Agregar anotación sobre el tamaño muestral del segmento
    n_text = ""
    if n_values:
        # Tomar solo el N del último período disponible para simplificar
        ultimo_periodo = ultimos_periodos[-1] if ultimos_periodos else None
        if ultimo_periodo and ultimo_periodo in n_values:
            n_text = f"<br>N segmento: {n_values[ultimo_periodo]} (último período)"
    
    # Crear el gráfico
    titulo = f"Evolución de {pregunta}"
    
    # Usar el nombre estético del tipo de segmento en el título
    if tipo_segmento != 'Total':
        titulo += f" - {segmento} ({tipo_segmento})"
    
    fig = px.line(
        df_combinado,
        x='MES_MED',
        y='FREC_PONDERADO',
        color='MARCA',
        markers=True,
        title=titulo + n_text,
        labels={
            'MES_MED': 'Período',
            'FREC_PONDERADO': 'Frecuencia Ponderada (%)',
            'MARCA': 'Marca'
        }
    )
    
    # Configurar el orden del eje X para que respete el orden cronológico
    fig.update_xaxes(
        categoryorder='array',
        categoryarray=ultimos_periodos
    )
    
    # Ajustar diseño
    fig.update_layout(
        plot_bgcolor='rgba(50, 50, 50, 0.1)',
        paper_bgcolor='rgba(70, 70, 70, 0.2)',
        font=dict(color='white'),
        xaxis_title="Período",
        yaxis_title="Frecuencia Ponderada (%)",
        legend_title_text="Marca",
        xaxis_tickangle=-45,
        yaxis=dict(range=[0, 100]),
        margin=dict(l=40, r=40, t=100, b=80),  # Aumentar el margen superior para título con N
        shapes=[
            dict(
                type="rect",
                xref="paper", yref="paper",
                x0=0, y0=0, x1=1, y1=1,
                line=dict(width=0),
                fillcolor="rgba(50, 50, 70, 0.2)",
                layer="below"
            )
        ]
    )
    
    # Mejorar la visualización de los puntos
    fig.update_traces(
        mode='lines+markers',
        marker=dict(size=8),
        line=dict(width=3)
    )
    
    return fig

# Funciones para la sección "Indicador Dimensiones"

def obtener_tipos_periodos_indice(df):
    """
    Obtiene los tipos de períodos disponibles para el indicador de dimensiones
    
    Args:
        df: DataFrame con los datos de índice
        
    Returns:
        Lista de tipos de periodos disponibles
    """
    if df is None or df.empty:
        return []
    
    if 'TIPO_MES' in df.columns:
        tipos = [str(tipo) for tipo in df['TIPO_MES'].dropna().unique() if tipo is not None]
        return sorted(tipos)
    
    return []

def obtener_periodos_especificos_indice(df, tipo_periodo=None):
    """
    Obtiene los períodos específicos disponibles para el indicador - CON ORDEN CRONOLÓGICO
    
    Args:
        df: DataFrame con los datos de índice
        tipo_periodo: Tipo de período opcional para filtrar
        
    Returns:
        Lista de períodos específicos disponibles ORDENADOS CRONOLÓGICAMENTE
    """
    if df is not None and 'MES_MED' in df.columns:
        df_filtrado = df.copy()
        
        if tipo_periodo and 'TIPO_MES' in df.columns:
            df_filtrado = df_filtrado.dropna(subset=['TIPO_MES'])
            df_filtrado = df_filtrado[df_filtrado['TIPO_MES'].astype(str) == str(tipo_periodo)]
            
        periodos_raw = [str(periodo) for periodo in df_filtrado['MES_MED'].dropna().unique()]
        periodos_sin_orden = sorted(periodos_raw)
        # APLICAR ORDEN CRONOLÓGICO
        periodos = ordenar_periodos_cronologicamente(periodos_sin_orden)
        return periodos
    
    return []

def obtener_tipos_segmentos_indice(df, tipo_periodo=None, periodo_especifico=None):
    """
    Obtiene los tipos de segmentos disponibles para el indicador filtrando por los criterios proporcionados
    
    Args:
        df: DataFrame con los datos de índice
        tipo_periodo: Tipo de período opcional para filtrar
        periodo_especifico: Período específico opcional para filtrar
        
    Returns:
        Lista de tipos de segmentos disponibles con nombres estéticos
    """
    if df is not None and 'TIPO_SEGMENTO' in df.columns:
        df_filtrado = df.copy()
        
        if tipo_periodo and 'TIPO_MES' in df.columns:
            df_filtrado = df_filtrado.dropna(subset=['TIPO_MES'])
            df_filtrado = df_filtrado[df_filtrado['TIPO_MES'].astype(str) == str(tipo_periodo)]
            
        if periodo_especifico and 'MES_MED' in df.columns:
            df_filtrado = df_filtrado.dropna(subset=['MES_MED'])
            df_filtrado = df_filtrado[df_filtrado['MES_MED'].astype(str) == str(periodo_especifico)]
        
        tipos_segmento_orig = [str(tipo) for tipo in df_filtrado['TIPO_SEGMENTO'].dropna().unique()]
        
        # Mapeo de nombres originales a nombres estéticos
        mapeo_nombres = {
            'ZONA2': 'ZONA: RM vs Regiones',
            'ZONA_RM': 'Zona Metropolitana',
            'ZONA_REGIONES': 'Zonas Ciudades',
            'Total': 'Total'
        }
        
        tipos_segmento = []
        for tipo in tipos_segmento_orig:
            if tipo in mapeo_nombres:
                tipos_segmento.append(mapeo_nombres[tipo])
            else:
                tipos_segmento.append(tipo)
        
        tipos_segmento = sorted(tipos_segmento)
        
        # Priorizar 'Total' si existe
        if 'Total' in tipos_segmento:
            tipos_segmento.remove('Total')
            tipos_segmento = ['Total'] + tipos_segmento
            
        return tipos_segmento
    
    return []

def obtener_segmentos_indice(df, tipo_periodo=None, periodo_especifico=None, tipo_segmento=None):
    """
    Obtiene los segmentos disponibles dentro de un tipo de segmento para el indicador
    
    Args:
        df: DataFrame con los datos de índice
        tipo_periodo: Tipo de período opcional para filtrar
        periodo_especifico: Período específico opcional para filtrar
        tipo_segmento: Tipo de segmento estético para filtrar
        
    Returns:
        Lista de segmentos disponibles
    """
    if df is not None and 'SEGMENTO' in df.columns:
        # Mapeo inverso para convertir de nombres estéticos a valores originales
        mapeo_inverso = {
            'ZONA: RM vs Regiones': 'ZONA2',
            'Zona Metropolitana': 'ZONA_RM',
            'Zonas Ciudades': 'ZONA_REGIONES',
            'Total': 'Total'
        }
        
        tipo_segmento_original = tipo_segmento
        if tipo_segmento in mapeo_inverso:
            tipo_segmento_original = mapeo_inverso[tipo_segmento]
        
        df_filtrado = df.copy()
        
        if tipo_periodo and 'TIPO_MES' in df.columns:
            df_filtrado = df_filtrado.dropna(subset=['TIPO_MES'])
            df_filtrado = df_filtrado[df_filtrado['TIPO_MES'].astype(str) == str(tipo_periodo)]
            
        if periodo_especifico and 'MES_MED' in df.columns:
            df_filtrado = df_filtrado.dropna(subset=['MES_MED'])
            df_filtrado = df_filtrado[df_filtrado['MES_MED'].astype(str) == str(periodo_especifico)]
            
        if tipo_segmento_original and 'TIPO_SEGMENTO' in df.columns:
            df_filtrado = df_filtrado.dropna(subset=['TIPO_SEGMENTO'])
            df_filtrado = df_filtrado[df_filtrado['TIPO_SEGMENTO'].astype(str) == str(tipo_segmento_original)]
        
        segmentos = [str(segmento) for segmento in df_filtrado['SEGMENTO'].dropna().unique()]
        return sorted(segmentos)
    
    return []

def grafico_indice_por_marcas(df, tipo_periodo=None, periodo_especifico=None, tipo_segmento=None, segmento=None):
    """
    Crea un gráfico de barras para el Índice Ponderado por marcas
    
    Args:
        df: DataFrame con los datos de índice
        tipo_periodo: Tipo de período opcional para filtrar
        periodo_especifico: Período específico opcional para filtrar
        tipo_segmento: Tipo de segmento estético opcional para filtrar
        segmento: Segmento específico opcional para filtrar
        
    Returns:
        Figura de Plotly
    """
    # Verificar que tenemos las columnas mínimas necesarias
    columnas_requeridas = ['MARCA', 'Indice_Ponderado']
    columnas_faltantes = [col for col in columnas_requeridas if col not in df.columns]
    
    if columnas_faltantes:
        return None
    
    # Mapeo inverso para convertir de nombres estéticos a valores originales
    mapeo_inverso = {
        'ZONA: RM vs Regiones': 'ZONA2',
        'Zona Metropolitana': 'ZONA_RM',
        'Zonas Ciudades': 'ZONA_REGIONES',
        'Total': 'Total'
    }
    
    tipo_segmento_original = tipo_segmento
    if tipo_segmento in mapeo_inverso:
        tipo_segmento_original = mapeo_inverso[tipo_segmento]
    
    # Construir filtro dinámicamente
    df_filtrado = df.copy()
    
    if tipo_periodo and 'TIPO_MES' in df.columns:
        df_filtrado = df_filtrado.dropna(subset=['TIPO_MES'])
        df_filtrado = df_filtrado[df_filtrado['TIPO_MES'].astype(str) == str(tipo_periodo)]
        
    if periodo_especifico and 'MES_MED' in df.columns:
        df_filtrado = df_filtrado.dropna(subset=['MES_MED'])
        df_filtrado = df_filtrado[df_filtrado['MES_MED'].astype(str) == str(periodo_especifico)]
        
    if tipo_segmento_original and 'TIPO_SEGMENTO' in df.columns:
        df_filtrado = df_filtrado.dropna(subset=['TIPO_SEGMENTO'])
        df_filtrado = df_filtrado[df_filtrado['TIPO_SEGMENTO'].astype(str) == str(tipo_segmento_original)]
        
    if segmento and 'SEGMENTO' in df.columns:
        df_filtrado = df_filtrado.dropna(subset=['SEGMENTO'])
        df_filtrado = df_filtrado[df_filtrado['SEGMENTO'].astype(str) == str(segmento)]
    
    if df_filtrado.empty:
        return None
    
    # Asegurar que Indice_Ponderado sea numérico
    try:
        df_filtrado['Indice_Ponderado'] = pd.to_numeric(df_filtrado['Indice_Ponderado'], errors='coerce')
        df_filtrado = df_filtrado.dropna(subset=['Indice_Ponderado'])
    except:
        pass
    
    # Ordenar por índice ponderado descendente
    try:
        df_ordenado = df_filtrado.sort_values('Indice_Ponderado', ascending=False)
    except:
        df_ordenado = df_filtrado
    
    # Construir título dinámicamente
    titulo = "Índice Ponderado por Marca"
    if periodo_especifico:
        titulo += f" - {periodo_especifico}"
    if tipo_periodo:
        titulo += f" ({tipo_periodo})"
    if segmento and tipo_segmento != 'Total':
        titulo += f" - {segmento} ({tipo_segmento})"
    
    # Crear figura con Plotly
    try:
        fig = px.bar(
            df_ordenado,
            x='MARCA',
            y='Indice_Ponderado',
            text='Indice_Ponderado',
            title=titulo,
            labels={
                'MARCA': 'Marca',
                'Indice_Ponderado': 'Índice Ponderado (%)'
            },
            color='Indice_Ponderado',
            color_continuous_scale='viridis'
        )
        
        # Calcular el máximo valor para el eje Y
        max_value = 100
        try:
            max_value = max(100, df_ordenado['Indice_Ponderado'].max() * 1.1)
        except:
            pass
        
        # Ajustar diseño
        fig.update_layout(
            plot_bgcolor='rgba(50, 50, 50, 0.1)',  
            paper_bgcolor='rgba(70, 70, 70, 0.2)',  
            font=dict(color='white'),
            xaxis_tickangle=-45,
            yaxis=dict(range=[0, max_value]),
            margin=dict(l=40, r=40, t=80, b=80),
            showlegend=False,  # No necesitamos leyenda para este gráfico
            shapes=[
                dict(
                    type="rect",
                    xref="paper", yref="paper",
                    x0=0, y0=0, x1=1, y1=1,
                    line=dict(width=0),
                    fillcolor="rgba(50, 50, 70, 0.2)",
                    layer="below"
                )
            ]
        )
        
        # Formatear texto de porcentaje
        fig.update_traces(
            texttemplate='%{y:.1f}%',
            textposition='outside'
        )
        
        return fig
    except Exception as e:
        print(f"Error al crear gráfico de índice: {e}")
        return None

def grafico_evolucion_indice_marcas(df, tipo_periodo, tipo_segmento, segmento, marcas_seleccionadas):
    """
    Crea un gráfico de evolución temporal del índice ponderado para las marcas seleccionadas.
    
    Args:
        df: DataFrame con los datos de índice
        tipo_periodo: Tipo de período para filtrar ('Mensual' o 'Bimensual')
        tipo_segmento: Tipo de segmento estético para filtrar
        segmento: Segmento específico para filtrar
        marcas_seleccionadas: Lista de marcas para incluir en el gráfico
        
    Returns:
        Figura de Plotly con el gráfico de evolución
    """
    # Mapeo inverso para convertir de nombres estéticos a valores originales
    mapeo_inverso = {
        'ZONA: RM vs Regiones': 'ZONA2',
        'Zona Metropolitana': 'ZONA_RM',
        'Zonas Ciudades': 'ZONA_REGIONES',
        'Total': 'Total'
    }
    
    tipo_segmento_original = tipo_segmento
    if tipo_segmento in mapeo_inverso:
        tipo_segmento_original = mapeo_inverso[tipo_segmento]
    
    # Filtrar datos
    df_filtrado = df.copy()
    
    if tipo_periodo and 'TIPO_MES' in df.columns:
        df_filtrado = df_filtrado[df_filtrado['TIPO_MES'].astype(str) == str(tipo_periodo)]
        
    if tipo_segmento_original != 'Total':
        if 'TIPO_SEGMENTO' in df_filtrado.columns:
            df_filtrado = df_filtrado[df_filtrado['TIPO_SEGMENTO'].astype(str) == str(tipo_segmento_original)]
            
        if 'SEGMENTO' in df_filtrado.columns:
            df_filtrado = df_filtrado[df_filtrado['SEGMENTO'].astype(str) == str(segmento)]
    else:
        # Para 'Total', buscar explícitamente filas donde SEGMENTO sea 'Total'
        if 'SEGMENTO' in df_filtrado.columns:
            df_filtrado = df_filtrado[df_filtrado['SEGMENTO'].astype(str) == 'Total']
    
    # Verificar que tengamos datos después de filtrar
    if df_filtrado.empty:
        return None
    
    # Verificar que tengamos las columnas necesarias
    columnas_requeridas = ['MARCA', 'Indice_Ponderado', 'MES_MED']
    if not all(col in df_filtrado.columns for col in columnas_requeridas):
        return None
    
    # Filtrar solo para las marcas seleccionadas
    df_filtrado = df_filtrado[df_filtrado['MARCA'].isin(marcas_seleccionadas)]
    
    # Asegurar que Indice_Ponderado sea numérico
    df_filtrado['Indice_Ponderado'] = pd.to_numeric(df_filtrado['Indice_Ponderado'], errors='coerce')
    df_filtrado = df_filtrado.dropna(subset=['Indice_Ponderado'])
    
    # Obtener todos los períodos únicos y aplicar orden cronológico
    todos_periodos_raw = sorted(df_filtrado['MES_MED'].unique())
    todos_periodos = ordenar_periodos_cronologicamente(todos_periodos_raw)
    
    # Tomar los últimos 10 períodos (o menos si no hay suficientes)
    ultimos_periodos = todos_periodos[-10:] if len(todos_periodos) > 10 else todos_periodos
    
    # Filtrar para mostrar solo los últimos 10 períodos
    df_filtrado = df_filtrado[df_filtrado['MES_MED'].isin(ultimos_periodos)]
    
    # Crear un mapeo para ordenar el eje X según el orden cronológico
    orden_x = {periodo: i for i, periodo in enumerate(ultimos_periodos)}
    df_filtrado['orden_x'] = df_filtrado['MES_MED'].map(orden_x)
    
    # Ordenar el DataFrame por orden cronológico y marca
    df_filtrado = df_filtrado.sort_values(['orden_x', 'MARCA'])
    
    # Crear el gráfico
    titulo = f"Evolución del Índice Ponderado"
    
    if tipo_segmento != 'Total':
        titulo += f" - {segmento} ({tipo_segmento})"
    
    fig = px.line(
        df_filtrado,
        x='MES_MED',
        y='Indice_Ponderado',
        color='MARCA',
        markers=True,
        title=titulo,
        labels={
            'MES_MED': 'Período',
            'Indice_Ponderado': 'Índice Ponderado (%)',
            'MARCA': 'Marca'
        }
    )
    
    # Configurar el orden del eje X para que respete el orden cronológico
    fig.update_xaxes(
        categoryorder='array',
        categoryarray=ultimos_periodos
    )
    
    # Ajustar diseño
    fig.update_layout(
        plot_bgcolor='rgba(50, 50, 50, 0.1)',
        paper_bgcolor='rgba(70, 70, 70, 0.2)',
        font=dict(color='white'),
        xaxis_title="Período",
        yaxis_title="Índice Ponderado (%)",
        legend_title_text="Marca",
        xaxis_tickangle=-45,
        yaxis=dict(range=[0, 100]),
        margin=dict(l=40, r=40, t=80, b=80),
        shapes=[
            dict(
                type="rect",
                xref="paper", yref="paper",
                x0=0, y0=0, x1=1, y1=1,
                line=dict(width=0),
                fillcolor="rgba(50, 50, 70, 0.2)",
                layer="below"
            )
        ]
    )
    
    # Mejorar la visualización de los puntos
    fig.update_traces(
        mode='lines+markers',
        marker=dict(size=8),
        line=dict(width=3)
    )
    
    return fig