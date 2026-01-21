import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os
from PIL import Image
import hashlib
from visualizaciones import (
    mostrar_perfil_demografico_completo,
    obtener_marcas_disponibles,
    obtener_periodos_disponibles,
    obtener_periodos_especificos,
    obtener_tipos_periodos_graficos,
    obtener_periodos_especificos_graficos,
    obtener_preguntas_disponibles,
    obtener_tipos_segmentos,
    obtener_segmentos,
    grafico_por_marcas,
    obtener_todos_periodos,
    obtener_marcas_para_evolucion,
    grafico_evolucion_marcas,
    # Nuevas funciones para Indicador Dimensiones
    obtener_tipos_periodos_indice,
    obtener_periodos_especificos_indice,
    obtener_tipos_segmentos_indice,
    obtener_segmentos_indice,
    grafico_indice_por_marcas,
    grafico_evolucion_indice_marcas
)

# ORDEN CRONOLÓGICO DE LOS MESES
ORDEN_MESES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']

def ordenar_periodos_cronologicamente(periodos_lista):
    """
    Ordena una lista de períodos según el orden cronológico de los meses.
    Maneja tanto períodos mensuales ('Ene', 'Feb') como bimensuales ('Ene/Feb', 'Mar/Abr').
    """
    if not periodos_lista:
        return []
    
    def obtener_indice_periodo(periodo):
        """
        Obtiene el índice cronológico de un período basado en su primer mes.
        """
        # Si es un período simple (mensual)
        if periodo in ORDEN_MESES:
            return ORDEN_MESES.index(periodo)
        
        # Si es un período bimensual (contiene '/')
        if '/' in periodo:
            primer_mes = periodo.split('/')[0].strip()
            if primer_mes in ORDEN_MESES:
                return ORDEN_MESES.index(primer_mes)
        
        # Si no se puede determinar, devolver un índice alto para que aparezca al final
        return len(ORDEN_MESES)
    
    # Ordenar los períodos usando la función auxiliar
    try:
        periodos_ordenados = sorted(periodos_lista, key=obtener_indice_periodo)
        return periodos_ordenados
    except Exception as e:
        # En caso de error, devolver la lista original
        print(f"Error al ordenar períodos: {e}")
        return periodos_lista

# Función para generar hash de contraseña
def make_hash(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

# Función para verificar el hash de la contraseña
def check_password(password, hashed_password):
    return make_hash(password) == hashed_password


# Función para crear la página de login
def login_page():
    st.title("Login")
    
    # Crear un contenedor para centrar el formulario
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        <style>
            .login-container {
                background-color: rgba(60, 60, 80, 0.3);
                padding: 20px;
                border-radius: 10px;
                margin-top: 20px;
            }
        </style>
        <div class="login-container">
        """, unsafe_allow_html=True)
        
        # ELIMINAMOS LA CARGA DEL LOGO AQUÍ
        
        st.markdown("<h2 style='text-align: center; color: white;'>Dashboard Cenco Malls</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #e0e1dd;'>Ingrese sus credenciales para acceder</p>", unsafe_allow_html=True)
        
        # Campos de ingreso de datos
        username = st.text_input("Usuario", key="user_input")
        password = st.text_input("Contraseña", type="password", key="pass_input")
        
        # Botón de login
        login_button = st.button("Iniciar Sesión", type="primary", key="login_button")
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Verificar credenciales cuando se presiona el botón de login
        if login_button:
            # Credenciales de ejemplo (En un entorno real debería usar una base de datos)
            # Puedes cambiar estas credenciales o agregar más según necesites
            users = {
                "admin": make_hash("admin123"),
                "user_cenco": make_hash("TrackingCenco_Activa")
            }
            
            if username in users and check_password(password, users[username]):
                st.session_state["authenticated"] = True
                st.session_state["username"] = username
                st.rerun()  # Cambiado de st.experimental_rerun()
            else:
                st.error("Usuario o contraseña incorrectos")
        
        # Nota de pie
        st.markdown("<p style='text-align: center; color: #e0e1dd; font-size: 0.8em;'>Dashboard desarrollado por Activa Research</p>", unsafe_allow_html=True)

# Configuración de la página
st.set_page_config(
    page_title="Dashboard Cenco Malls",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos generales que deben cargarse antes que cualquier elemento
st.markdown("""
    <style>
        /* Ajustar barra lateral para eliminar espacios y crear apariencia integrada */
        [data-testid="stSidebar"] {
            background-color: #24155f !important;
            background-color: rgba(36,21,95,255) !important;
            padding-top: 0 !important;
            padding-left: 0 !important;
            padding-right: 0 !important;
        }
        
        /* Ajustar contenedor de la barra lateral */
        section[data-testid="stSidebar"] > div {
            padding-top: 0 !important;
            padding-left: 0 !important;
            padding-right: 0 !important;
        }
        
        /* Eliminar margen superior del primer elemento en la barra lateral */
        section[data-testid="stSidebar"] > div > div:first-child {
            margin-top: 0 !important;
        }
    </style>
""", unsafe_allow_html=True)

# Función para añadir estilo personalizado con tema oscuro
def add_custom_style():
    st.markdown(
        """
        <style>
        /* Fondo principal oscuro para toda la aplicación que armonice con el morado */
        .stApp {
            background-color: #151329;  /* Oscuro con un ligero tinte morado */
        }
        
        /* Estilo para el área de contenido principal */
        .css-18e3th9 {
            padding: 1.5rem;
            border-radius: 10px;
            background-color: #1e1a36;  /* Un tono oscuro con matiz morado para el contenido */
            color: #e0e1dd;  /* Texto en color claro */
            margin: 10px;
        }
        
        /* Estilo para la barra lateral */
        .css-1d391kg, .css-1fcdlhc {
            background-color: #24155f;  /* Color morado/azul oscuro del logo */
            background-color: rgba(36,21,95,255);  /* Equivalente en RGBA */
            padding: 1.5rem;
            border-radius: 0 10px 10px 0;
        }
        
        /* Estilos para títulos */
        h1, h2, h3, h4, h5, h6 {
            color: #e0e1dd !important;  /* Texto de títulos en color claro */
        }
        
        /* Estilos para texto normal */
        p, label, .stMarkdown {
            color: #e0e1dd;
        }
        
        /* Mejorar la apariencia de los gráficos */
        [data-testid="stPlotlyChart"] {
            border-radius: 10px;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.3);
            margin-bottom: 20px;
            padding: 15px;
            background-color: #2c3e50;  /* Fondo más oscuro para los gráficos */
        }
        
        /* Estilo para los widgets de entrada y selección */
        .stSelectbox, .stMultiselect {
            background-color: #2c3e50;
            border-radius: 5px;
            color: #e0e1dd;
        }
        
        /* Estilo para cajas de información */
        .stAlert {
            background-color: #2c3e50;
            color: #e0e1dd;
        }
        
        /* Estilo para los radios y checkboxes */
        .stRadio, .stCheckbox {
            color: #e0e1dd;
        }
        
        /* Estilo para los bordes de los widgets */
        div[data-baseweb="select"] > div {
            background-color: #2c3e50;
            border-color: #4a5568;
        }
        
        /* Estilo para dropdown abiertos */
        div[data-baseweb="popover"] {
            background-color: #2c3e50;
            color: #e0e1dd;
            border-color: #4a5568;
        }
        
        /* Estilo para botones */
        .stButton > button {
            background-color: #3498db;
            color: white;
            border-radius: 5px;
            border: none;
        }
        
        .stButton > button:hover {
            background-color: #2980b9;
        }
        
        /* Integrar mejor el logo con la barra lateral */
        .sidebar-logo {
            display: flex;
            justify-content: center;
            margin-bottom: 30px;
            margin-top: 10px;
            padding: 0;
            background-color: #24155f;
            background-color: rgba(36,21,95,255);
        }
        
        .sidebar-logo img {
            max-width: 85%;
            border-radius: 0;
            box-shadow: none;
            background-color: transparent;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

# Agregar estilos personalizados
add_custom_style()

# Inicializar variables de sesión para la autenticación
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if "username" not in st.session_state:
    st.session_state["username"] = None

# Si no está autenticado, mostrar la página de login
if not st.session_state["authenticated"]:
    login_page()
else:
    # Título principal del dashboard (solo visible después de iniciar sesión)
    st.markdown("<h1 style='text-align: center;'>Dashboard Cenco Malls</h1>", unsafe_allow_html=True)
    #st.markdown("Lorem ipsum dolor sit amet, consectetur adipiscing elit.")

    # Función para cargar datos
    @st.cache_data
    def cargar_datos():
        try:
            datos = {
                "demograficos_mensual": None,
                "demograficos_bimensual": None,
                "mensual": {},
                "bimensual": {},
                "indice_bimensual": None  # Nuevo campo para los datos de índice
            }
            
            # Lista de nombres de archivos base (sin sufijo)
            nombres_archivos = [
                "conocimiento", 
                "u2m", 
                "entretencion", 
                "tiendas", 
                "preocupacion", 
                "seguridad", 
                "demograficos",
                "netos"
            ]
            
            # Cargar datos demográficos
            try:
                ruta_demografico_mensual = "data/output/demograficos_mensual.csv"
                if os.path.exists(ruta_demografico_mensual):
                    datos["demografico_mensual"] = pd.read_csv(ruta_demografico_mensual)
                    # Asegurarse de que tenga la columna TIPO_MES
                    if 'TIPO_MES' not in datos["demografico_mensual"].columns:
                        datos["demografico_mensual"]['TIPO_MES'] = 'Mensual'
            except Exception as e:
                st.warning(f"No se pudo cargar el archivo demografico_mensual.csv: {e}")
                
            try:
                ruta_demografico_bimensual = "data/output/demograficos_bimensual.csv"
                if os.path.exists(ruta_demografico_bimensual):
                    datos["demografico_bimensual"] = pd.read_csv(ruta_demografico_bimensual)
                    # Asegurarse de que tenga la columna TIPO_MES
                    if 'TIPO_MES' not in datos["demografico_bimensual"].columns:
                        datos["demografico_bimensual"]['TIPO_MES'] = 'Bimensual'
            except Exception as e:
                st.warning(f"No se pudo cargar el archivo demografico_bimensual.csv: {e}")
            
            # Cargar datos de índice bimensual
            try:
                ruta_indice_bimensual = "data/output/indice_bimensual.csv"
                if os.path.exists(ruta_indice_bimensual):
                    datos["indice_bimensual"] = pd.read_csv(ruta_indice_bimensual)
                    # Asegurarse de que tenga la columna TIPO_MES
                    if 'TIPO_MES' not in datos["indice_bimensual"].columns:
                        datos["indice_bimensual"]['TIPO_MES'] = 'Bimensual'
            except Exception as e:
                st.warning(f"No se pudo cargar el archivo indice_bimensual.csv: {e}")
            
            # Cargar datos mensuales
            for nombre in nombres_archivos:
                try:
                    ruta_archivo = f"data/output/{nombre}_mensual.csv"
                    if os.path.exists(ruta_archivo):
                        datos["mensual"][nombre] = pd.read_csv(ruta_archivo)
                        # Asegurarse de que tenga la columna TIPO_MES
                        if 'TIPO_MES' not in datos["mensual"][nombre].columns:
                            datos["mensual"][nombre]['TIPO_MES'] = 'Mensual'
                except Exception as e:
                    st.warning(f"No se pudo cargar el archivo {nombre}_mensual.csv: {e}")
            
            # Cargar datos bimensuales
            for nombre in nombres_archivos:
                try:
                    ruta_archivo = f"data/output/{nombre}_bimensual.csv"
                    if os.path.exists(ruta_archivo):
                        datos["bimensual"][nombre] = pd.read_csv(ruta_archivo)
                        # Asegurarse de que tenga la columna TIPO_MES
                        if 'TIPO_MES' not in datos["bimensual"][nombre].columns:
                            datos["bimensual"][nombre]['TIPO_MES'] = 'Bimensual'
                except Exception as e:
                    st.warning(f"No se pudo cargar el archivo {nombre}_bimensual.csv: {e}")
            
            return datos
            
        except Exception as e:
            st.error(f"Error general al cargar los datos: {e}")
            return None

    # Barra lateral con logo
    with st.sidebar:
        # Quitar el padding default de Streamlit para la barra lateral
        st.markdown("""
            <style>
                [data-testid="stSidebar"] {
                    padding-top: 0 !important;
                }
                .css-1vq4p4l {padding-top: 0 !important;}
                .css-163ttbj {padding-top: 0 !important;}
                .css-1d391kg {padding-top: 0 !important;}
            </style>
        """, unsafe_allow_html=True)
        
        # Agregar logo al inicio de la barra lateral
        st.markdown('<div class="sidebar-logo">', unsafe_allow_html=True)
        
        # Intentar cargar el logo desde la carpeta de activos
        try:
            logo_path = "assets/logo_cenco.png"  # Ajusta la ruta según la ubicación de tu logo
            if os.path.exists(logo_path):
                st.image(logo_path, use_container_width=True)
            else:
                # Si no existe el archivo, mostrar un mensaje
                st.warning("Logo no encontrado. Coloca el archivo 'logo_cenco.png' en la carpeta 'assets/'")
        except Exception as e:
            st.error(f"Error al cargar el logo: {e}")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Información del usuario logueado
        st.markdown(f"""
        <div style='background-color: rgba(50, 50, 70, 0.3); padding: 10px; border-radius: 5px; margin-bottom: 20px;'>
            <p style='margin:0; color: #e0e1dd;'>Usuario: <strong>{st.session_state["username"]}</strong></p>
        </div>
        """, unsafe_allow_html=True)
        
        # Título de navegación
        st.title("Navegación")
        
        # Selección de página
        pagina = st.radio(
            "Seleccione el tipo de visualización:",
            ["Perfilamiento Demográfico", "Gráfico por Marcas", "Indicador Dimensiones"],
            key="navegacion_principal"
        )
        
        # Botón de cierre de sesión al final de la barra lateral
        st.markdown("---")
        if st.button("Cerrar Sesión", key="logout_button"):
            st.session_state["authenticated"] = False
            st.session_state["username"] = None
            st.rerun() 

    # Cargar datos solo si es necesario
    try:
        data = cargar_datos()
        if data is None:
            st.warning("No se pudieron cargar los datos. Por favor, verifica que los archivos CSV estén en la carpeta 'data/output/'.")
    except Exception as e:
        st.error(f"Error al intentar cargar los datos: {e}")
        st.stop()

    # Renderizar la página seleccionada
    if pagina == "Perfilamiento Demográfico":
        st.header("Perfilamiento Demográfico - Clientes Habituales")
        
        # Obtener el DataFrame correcto para los datos demográficos
        df_demografico = None
        tipos_periodos_disponibles = []
        
        if data["demografico_mensual"] is not None:
            if "TIPO_MES" in data["demografico_mensual"].columns:
                mensual_disponible = "Mensual" in data["demografico_mensual"]["TIPO_MES"].unique()
                if mensual_disponible:
                    tipos_periodos_disponibles.append("Mensual")
            else:
                tipos_periodos_disponibles.append("Mensual")
        
        if data["demografico_bimensual"] is not None:
            if "TIPO_MES" in data["demografico_bimensual"].columns:
                bimensual_disponible = "Bimensual" in data["demografico_bimensual"]["TIPO_MES"].unique()
                if bimensual_disponible:
                    tipos_periodos_disponibles.append("Bimensual")
            else:
                tipos_periodos_disponibles.append("Bimensual")
        
        # Si no hay tipos de periodos disponibles, usar al menos uno por defecto
        if not tipos_periodos_disponibles:
            tipos_periodos_disponibles = ["Mensual"]
        
        # Crear contenedor para los filtros
        filtro_container = st.container()
        
        with filtro_container:
            col1, col2, col3 = st.columns(3)
            
            # Selector de período (Mensual/Bimensual) primero
            with col1:
                periodo_seleccionado = st.selectbox(
                    "Tipo de período:",
                    options=tipos_periodos_disponibles,
                    index=0,  # Por defecto el primer período disponible
                    key="selector_tipo_periodo"
                )
                
                # Determinar qué dataframe usar basado en la selección
                if periodo_seleccionado == "Mensual":
                    df_demografico = data["demografico_mensual"]
                else:
                    df_demografico = data["demografico_bimensual"]
                
                # Si el DataFrame tiene una columna TIPO_MES, filtrar por el tipo seleccionado
                if df_demografico is not None and "TIPO_MES" in df_demografico.columns:
                    df_demografico = df_demografico[df_demografico["TIPO_MES"] == periodo_seleccionado]
                
            # Selector de período específico (mes o bimestre) - CON ORDEN CRONOLÓGICO
            with col2:
                # Obtener los períodos específicos disponibles
                periodos_especificos_raw = obtener_periodos_especificos(df_demografico, periodo_seleccionado)
                # Ordenar cronológicamente
                periodos_especificos = ordenar_periodos_cronologicamente(periodos_especificos_raw)
                
                periodo_especifico = st.selectbox(
                    "Período específico:",
                    options=periodos_especificos,
                    index=len(periodos_especificos)-1 if periodos_especificos else 0,  # Por defecto el último período disponible
                    key="selector_periodo_especifico"
                )
                
                # Si el DataFrame tiene una columna PERIODO, crear una copia filtrada por el período específico
                df_filtrado = df_demografico
                if df_demografico is not None and "PERIODO" in df_demografico.columns and periodo_especifico:
                    df_filtrado = df_demografico[df_demografico["PERIODO"] == periodo_especifico]
            
            # Selector de marca con Cenco Mall como predeterminado
            with col3:
                try:
                    # Obtener las marcas disponibles para el período y tipo seleccionados
                    marcas_disponibles = obtener_marcas_disponibles(df_filtrado, periodo_seleccionado, periodo_especifico)
                    marca_seleccionada = st.selectbox(
                        "Seleccione una marca:",
                        options=marcas_disponibles,
                        index=marcas_disponibles.index("Cenco Malls") if "Cenco Malls" in marcas_disponibles else 0,
                        key="selector_marca_perfil"
                    )
                except Exception as e:
                    st.error(f"Error al cargar las marcas: {e}")
                    marca_seleccionada = "Cenco Malls"
        
        # Descripción
        st.markdown("""
        Esta sección muestra el perfil demográfico de los clientes habituales de la marca seleccionada.
        Los datos incluyen distribución por sexo, edad, grupo socioeconómico (GSE), zonas en la Región Metropolitana y regiones.
        """)
        
        # Línea separadora
        st.markdown("---")
        
        # Subtítulo con la marca seleccionada
        st.subheader(f"Perfil demográfico: {marca_seleccionada} ({periodo_seleccionado} - {periodo_especifico})")
        
        # Mostrar los gráficos del perfil demográfico
        if df_demografico is not None:
            mostrar_perfil_demografico_completo(df_demografico, marca_seleccionada, periodo_seleccionado, periodo_especifico)
        else:
            st.error("No se pudieron cargar los datos demográficos.")

    elif pagina == "Gráfico por Marcas":
        st.header("Gráfico por Marcas")
        
        # Determinar qué conjunto de datos usar de forma dinámica
        if not data:
            st.error("No se encontraron datos para mostrar.")
        else:
            # Obtener DataFrames que contengan datos relevantes, EXCLUYENDO los "netos"
            dfs_disponibles = []
            
            # Primero identificar las claves disponibles en el diccionario data
            tipos_disponibles = []
            for tipo in data.keys():
                if isinstance(data[tipo], dict) and data[tipo]:  # Verificar que sea un diccionario no vacío
                    tipos_disponibles.append(tipo)
            
            # Para cada tipo disponible, verificar los DataFrames que contienen
            for tipo in tipos_disponibles:
                for dimension, df in data[tipo].items():
                    # MODIFICADO: Excluimos los DataFrames "netos"
                    if (dimension != "netos" and df is not None and not df.empty and 
                        'PREGUNTA' in df.columns and 
                        'MARCA' in df.columns and 
                        'FREC_PONDERADO' in df.columns):
                        dfs_disponibles.append(df)
            
            # Si no hay DataFrames disponibles, mostrar error
            if not dfs_disponibles:
                st.error("No se encontraron datasets con los campos requeridos para esta visualización.")
            else:
                # Concatenar todos los DataFrames para tener un conjunto unificado (excluyendo netos)
                df_completo = pd.concat(dfs_disponibles, ignore_index=True)
                
                # Verificar si tenemos los datos mínimos necesarios
                if ('MARCA' not in df_completo.columns or 
                    'FREC_PONDERADO' not in df_completo.columns or 
                    'SEGMENTO' not in df_completo.columns):
                    st.error("Los datos no contienen las columnas necesarias (MARCA, FREC_PONDERADO, SEGMENTO).")
                else:
                    # Comprobar si hay información de tipo de período disponible
                    tiene_tipo_periodo = 'TIPO_MES' in df_completo.columns
                    tiene_periodo = 'MES_MED' in df_completo.columns
                    tiene_pregunta = 'PREGUNTA' in df_completo.columns
                    tiene_tipo_segmento = 'TIPO_SEGMENTO' in df_completo.columns
                    
                    # -------------------------------------------------
                    # SECCIÓN DE GRÁFICOS DE DIMENSIONES (AHORA PRIMERO)
                    # -------------------------------------------------
                    st.header("Gráficos de Dimensiones")
                    
                    # Descripción general de la sección de dimensiones
                    st.markdown("""
                    En esta sección se muestran los gráficos de dimensiones, representados por los datos netos.
                    """)
                    
                    # Obtener DataFrames específicos de netos
                    dfs_netos = []
                    if "mensual" in data and "netos" in data["mensual"]:
                        dfs_netos.append(data["mensual"]["netos"])
                    if "bimensual" in data and "netos" in data["bimensual"]:
                        dfs_netos.append(data["bimensual"]["netos"])
                    
                    # Verificar si hay datos disponibles
                    if not dfs_netos:
                        st.warning("No se encontraron datos de dimensiones para visualizar.")
                    else:
                        # Concatenar todos los DataFrames netos para análisis
                        df_netos = pd.concat(dfs_netos, ignore_index=True)
                        
                        # -------------------------------------------------
                        # Gráfico de Dimensiones por Marcas
                        # -------------------------------------------------
                        st.subheader("Gráfico de Dimensiones por Marcas")
                        
                        # Descripción del gráfico de dimensiones
                        st.markdown("""
                        Esta sección muestra los datos de dimensiones de valoración para las distintas marcas.
                        Los datos se muestran como porcentajes ponderados.
                        """)
                        
                        # Filtros para el gráfico de dimensiones
                        netos_container = st.container()
                        
                        with netos_container:
                            # Primera fila de filtros - 2 columnas
                            col1, col2 = st.columns(2)
                            
                            # Filtro de tipo de período
                            with col1:
                                netos_tipos_periodos = obtener_tipos_periodos_graficos(df_netos)
                                netos_tipo_periodo = st.selectbox(
                                    "Tipo de período",
                                    options=netos_tipos_periodos,
                                    index=0 if netos_tipos_periodos else 0,
                                    key="netos_tipo_periodo"
                                )
                            
                            # Filtro de período específico - CON ORDEN CRONOLÓGICO
                            with col2:
                                netos_periodos_raw = obtener_periodos_especificos_graficos(df_netos, netos_tipo_periodo)
                                netos_periodos = ordenar_periodos_cronologicamente(netos_periodos_raw)
                                netos_periodo = st.selectbox(
                                    "Período específico",
                                    options=netos_periodos,
                                    index=len(netos_periodos)-1 if netos_periodos else 0,
                                    key="netos_periodo_especifico"
                                )
                            
                            # Segunda fila de filtros - 2 columnas
                            col3, col4 = st.columns(2)
                            
                            # Filtro de pregunta
                            with col3:
                                netos_preguntas = obtener_preguntas_disponibles(df_netos, netos_tipo_periodo, netos_periodo)
                                netos_pregunta = st.selectbox(
                                    "Atributo",
                                    options=netos_preguntas,
                                    index=0 if netos_preguntas else 0,
                                    key="netos_pregunta"
                                )
                            
                            # Filtro de tipo de segmento
                            with col4:
                                netos_tipos_segmento = obtener_tipos_segmentos(df_netos, netos_tipo_periodo, netos_periodo, netos_pregunta)
                                netos_tipo_segmento = st.selectbox(
                                    "Tipo de segmento",
                                    options=netos_tipos_segmento,
                                    index=0 if netos_tipos_segmento else 0,
                                    key="netos_tipo_segmento"
                                )
                        
                        # Construir subtítulo dinámicamente
                        subtitulo_netos = "Valoración de dimensiones por marcas"
                        if netos_pregunta:
                            subtitulo_netos += f": {netos_pregunta}"
                        
                        st.subheader(subtitulo_netos)
                        
                        # Crear filtros para la función de gráfico
                        filtros_netos = {
                            "tipo_periodo": netos_tipo_periodo,
                            "periodo_especifico": netos_periodo,
                            "pregunta": netos_pregunta,
                            "tipo_segmento": netos_tipo_segmento
                        }

                        
                        
                        # Generar y mostrar el gráfico de dimensiones
                        fig_netos = grafico_por_marcas(df_netos, **filtros_netos)
                        
                        if fig_netos:
                            st.plotly_chart(fig_netos, use_container_width=True)
                        else:
                            st.warning("No hay datos de dimensiones disponibles para los filtros seleccionados.")
                        
                        st.markdown("---")
                        
                        # -------------------------------------------------
                        # Gráfico Evolutivo de Dimensiones
                        # -------------------------------------------------
                        st.subheader("Gráfico Evolutivo de Dimensiones")
                        
                        # Descripción del gráfico evolutivo de dimensiones
                        st.markdown("""
                        Esta sección muestra la evolución temporal de las dimensiones de las marcas seleccionadas.
                        Se muestran los últimos 12 períodos disponibles.
                        """)
                        
                        # Filtros para el gráfico evolutivo de dimensiones
                        evol_netos_container = st.container()
                        
                        with evol_netos_container:
                            # Primera fila de filtros
                            col1, col2 = st.columns(2)
                            
                            # Filtro de tipo de período
                            with col1:
                                evol_netos_tipo_periodo = st.selectbox(
                                    "Tipo de período",
                                    options=netos_tipos_periodos,
                                    index=0 if netos_tipos_periodos else 0,
                                    key="evolucion_netos_tipo_periodo"
                                )
                            
                            # Filtro de pregunta
                            with col2:
                                evol_netos_preguntas = obtener_preguntas_disponibles(df_netos, evol_netos_tipo_periodo)
                                evol_netos_pregunta = st.selectbox(
                                    "Atributo",
                                    options=evol_netos_preguntas,
                                    index=0 if evol_netos_preguntas else 0,
                                    key="evolucion_netos_pregunta"
                                )
                            
                            # Segunda fila de filtros
                            col3, col4 = st.columns(2)
                            
                            # Filtro de tipo de segmento
                            with col3:
                                evol_netos_tipos_segmento = obtener_tipos_segmentos(
                                    df_netos, evol_netos_tipo_periodo, pregunta=evol_netos_pregunta
                                )
                                evol_netos_tipo_segmento = st.selectbox(
                                    "Tipo de segmento",
                                    options=evol_netos_tipos_segmento,
                                    index=0 if evol_netos_tipos_segmento else 0,
                                    key="evolucion_netos_tipo_segmento"
                                )
                            
                            # Filtro de segmento específico
                            with col4:
                                evol_netos_segmentos = obtener_segmentos(
                                    df_netos, evol_netos_tipo_periodo, 
                                    pregunta=evol_netos_pregunta, 
                                    tipo_segmento=evol_netos_tipo_segmento
                                )
                                # Si no hay segmentos disponibles, usar "Total"
                                if not evol_netos_segmentos:
                                    evol_netos_segmentos = ["Total"]
                                    
                                evol_netos_segmento = st.selectbox(
                                    "Segmento",
                                    options=evol_netos_segmentos,
                                    index=0,
                                    key="evolucion_netos_segmento"
                                )
                            
                            # Selección de marcas (multiselect) para dimensiones
                            todas_marcas_netos = obtener_marcas_para_evolucion(dfs_netos)
                            
                            # Preseleccionar Cenco Mall y Mallplaza si están disponibles
                            marcas_default_netos = []
                            if "Cenco Malls" in todas_marcas_netos:
                                marcas_default_netos.append("Cenco Malls")
                            if "Mallplaza" in todas_marcas_netos:
                                marcas_default_netos.append("Mallplaza")
                            
                            evol_netos_marcas = st.multiselect(
                                "Marcas a mostrar",
                                options=todas_marcas_netos,
                                default=marcas_default_netos,
                                key="evolucion_netos_marcas"
                            )
                        
                        # Si no se seleccionó ninguna marca, mostrar advertencia
                        if not evol_netos_marcas:
                            st.warning("Seleccione al menos una marca para mostrar el gráfico.")
                        else:
                            # Generar y mostrar el gráfico evolutivo de dimensiones
                            fig_evol_netos = grafico_evolucion_marcas(
                                dfs_netos, 
                                evol_netos_tipo_periodo, 
                                evol_netos_pregunta, 
                                evol_netos_tipo_segmento, 
                                evol_netos_segmento, 
                                evol_netos_marcas
                            )
                            
                            if fig_evol_netos:
                                st.plotly_chart(fig_evol_netos, use_container_width=True)
                            else:
                                st.warning("No hay suficientes datos disponibles para generar el gráfico evolutivo de dimensiones con los filtros seleccionados.")
                    
                    # -------------------------------------------------
                    # SECCIÓN DE GRÁFICOS DE ATRIBUTOS (AHORA DESPUÉS)
                    # -------------------------------------------------
                    st.markdown("---")
                    st.header("Gráficos de Atributos")
                    
                    # Crear los filtros dinámicamente según los datos disponibles
                    filtros = []
                    
                    # Crear contenedor de filtros
                    filtro_container = st.container()
                    
                    with filtro_container:
                        # Primera fila de filtros - 2 columnas
                        col1, col2 = st.columns(2)
                        
                        # Filtro de tipo de período si está disponible
                        tipo_analisis = None
                        if tiene_tipo_periodo:
                            with col1:
                                tipos_periodos = obtener_tipos_periodos_graficos(df_completo)
                                if tipos_periodos:
                                    tipo_analisis = st.selectbox(
                                        "Tipo de período", 
                                        options=tipos_periodos,
                                        index=0,
                                        key="graficos_tipo_periodo"
                                    )
                                    filtros.append(("tipo_periodo", tipo_analisis))
                        
                        # Filtro de período específico si está disponible - CON ORDEN CRONOLÓGICO
                        periodo_seleccionado = None
                        if tiene_periodo:
                            with col2:
                                periodos_disponibles_raw = obtener_periodos_especificos_graficos(df_completo, tipo_analisis)
                                periodos_disponibles = ordenar_periodos_cronologicamente(periodos_disponibles_raw)
                                if periodos_disponibles:
                                    periodo_seleccionado = st.selectbox(
                                        "Período específico", 
                                        options=periodos_disponibles,
                                        index=len(periodos_disponibles)-1,
                                        key="graficos_periodo_especifico"
                                    )
                                    filtros.append(("periodo_especifico", periodo_seleccionado))
                        
                        # Segunda fila de filtros - 2 columnas
                        col3, col4 = st.columns(2)
                        
                        # Filtro de pregunta si está disponible
                        pregunta_seleccionada = None
                        if tiene_pregunta:
                            with col3:
                                preguntas_disponibles = obtener_preguntas_disponibles(
                                    df_completo, tipo_analisis, periodo_seleccionado
                                )
                                if preguntas_disponibles:
                                    pregunta_seleccionada = st.selectbox(
                                        "Atributo", 
                                        options=preguntas_disponibles,
                                        index=0,
                                        key="graficos_pregunta"
                                    )
                                    filtros.append(("pregunta", pregunta_seleccionada))
                        
                        # Filtro de tipo de segmento si está disponible
                        tipo_segmento_seleccionado = None
                        if tiene_tipo_segmento:
                            with col4:
                                tipos_segmentos = obtener_tipos_segmentos(
                                    df_completo, tipo_analisis, periodo_seleccionado, pregunta_seleccionada
                                )
                                if tipos_segmentos:
                                    tipo_segmento_seleccionado = st.selectbox(
                                        "Tipo de segmento", 
                                        options=tipos_segmentos,
                                        index=0,
                                        key="graficos_tipo_segmento"
                                    )
                                    filtros.append(("tipo_segmento", tipo_segmento_seleccionado))
                    
                    # Descripción dinámica basada en los filtros seleccionados
                    descripcion = "Esta sección muestra la valoración de las distintas marcas"
                    
                    if pregunta_seleccionada:
                        descripcion += f" para '{pregunta_seleccionada}'"
                    
                    if periodo_seleccionado:
                        descripcion += f" en el período {periodo_seleccionado}"
                        
                        if tipo_analisis:
                            descripcion += f" ({tipo_analisis})"
                    
                    if tipo_segmento_seleccionado:
                        descripcion += f", segmentada por {tipo_segmento_seleccionado}"
                    
                    descripcion += ". Los datos se muestran como frecuencias ponderadas."
                    
                    st.markdown(descripcion)
                    
                    # Construir subtítulo dinámicamente
                    subtitulo = "Valoración de marcas"
                    if pregunta_seleccionada:
                        subtitulo += f": {pregunta_seleccionada}"
                    
                    st.subheader(subtitulo)
                    
                    # Crear un diccionario con los filtros seleccionados para pasarlo a la función
                    filtros_dict = {k: v for k, v in filtros}
                    
                    # Generar y mostrar el gráfico
                    fig = grafico_por_marcas(df_completo, **filtros_dict)
                    
                    if fig:
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.warning("No hay datos disponibles para los filtros seleccionados.")
               
                    st.markdown("---")
                    
                    # -------------------------------------------------
                    # Gráfico Evolutivo de Marca - Sin incluir "netos"
                    # -------------------------------------------------
                    st.subheader("Gráfico Evolutivo de Marca")
                    
                    # Descripción del gráfico evolutivo
                    st.markdown("""
                    Esta sección muestra la evolución temporal de las marcas seleccionadas para una pregunta específica.
                    Se muestran los últimos 12 períodos disponibles.
                    """)
                    
                    # Filtros para el gráfico evolutivo
                    evol_container = st.container()
                    
                    with evol_container:
                        # Primera fila de filtros
                        col1, col2 = st.columns(2)
                        
                        # Filtro de tipo de período
                        with col1:
                            evol_tipo_periodo = st.selectbox(
                                "Tipo de período",
                                options=tipos_periodos,
                                index=0,
                                key="evolucion_tipo_periodo"
                            )
                        
                        # Filtro de pregunta
                        with col2:
                            evol_preguntas = obtener_preguntas_disponibles(df_completo, evol_tipo_periodo)
                            evol_pregunta = st.selectbox(
                                "Atributo",
                                options=evol_preguntas,
                                index=0 if evol_preguntas else 0,
                                key="evolucion_pregunta"
                            )
                        
                        # Segunda fila de filtros
                        col3, col4 = st.columns(2)
                        
                        # Filtro de tipo de segmento
                        with col3:
                            evol_tipos_segmento = obtener_tipos_segmentos(df_completo, evol_tipo_periodo, pregunta=evol_pregunta)
                            evol_tipo_segmento = st.selectbox(
                                "Tipo de segmento",
                                options=evol_tipos_segmento,
                                index=0 if evol_tipos_segmento else 0,
                                key="evolucion_tipo_segmento"
                            )
                        
                        # Filtro de segmento específico
                        with col4:
                            evol_segmentos = obtener_segmentos(df_completo, evol_tipo_periodo, pregunta=evol_pregunta, tipo_segmento=evol_tipo_segmento)
                            # Si no hay segmentos disponibles, usar "Total"
                            if not evol_segmentos:
                                evol_segmentos = ["Total"]
                                
                            evol_segmento = st.selectbox(
                                "Segmento",
                                options=evol_segmentos,
                                index=0,
                                key="evolucion_segmento"
                            )
                        
                        # Selección de marcas (multiselect) - Usando dfs_disponibles, sin netos
                        todas_marcas = obtener_marcas_para_evolucion(dfs_disponibles)
                        
                        # Preseleccionar Cenco Mall y Mallplaza si están disponibles
                        marcas_default = []
                        if "Cenco Malls" in todas_marcas:
                            marcas_default.append("Cenco Malls")
                        if "Mallplaza" in todas_marcas:
                            marcas_default.append("Mallplaza")
                        
                        evol_marcas = st.multiselect(
                            "Marcas a mostrar",
                            options=todas_marcas,
                            default=marcas_default,
                            key="evolucion_marcas"
                        )
                    
                    # Si no se seleccionó ninguna marca, mostrar advertencia
                    if not evol_marcas:
                        st.warning("Seleccione al menos una marca para mostrar el gráfico.")
                    else:
                        # Generar y mostrar el gráfico evolutivo - Usando dfs_disponibles, sin netos
                        fig_evol = grafico_evolucion_marcas(
                            dfs_disponibles, 
                            evol_tipo_periodo, 
                            evol_pregunta, 
                            evol_tipo_segmento, 
                            evol_segmento, 
                            evol_marcas
                        )
                        
                        if fig_evol:
                            st.plotly_chart(fig_evol, use_container_width=True)
                        else:
                            st.warning("No hay suficientes datos disponibles para generar el gráfico evolutivo con los filtros seleccionados.")

    elif pagina == "Indicador Dimensiones":
        st.header("Indicador Dimensiones")
        
        # Verificar que tengamos los datos de índice
        if data["indice_bimensual"] is None:
            st.error("No se encontraron datos de índice bimensual. Verifica que el archivo 'indice_bimensual.csv' esté en la carpeta 'data/output/'.")
        else:
            df_indice = data["indice_bimensual"]
            
            # Descripción de la sección
            st.markdown("""
            Esta sección muestra el índice ponderado de dimensiones por marcas. El índice combina las valoraciones 
            de las dimensiones Entretencion, Bienestar, Impecable y Humana en un indicador único.
            """)
            
            # -------------------------------------------------
            # Gráfico de Índice Ponderado por Marcas
            # -------------------------------------------------
            st.subheader("Índice Ponderado por Marcas")
            
            # Filtros para el gráfico de índice
            indice_container = st.container()
            
            with indice_container:
                # Primera fila de filtros - 2 columnas
                col1, col2 = st.columns(2)
                
                # Filtro de tipo de período
                with col1:
                    indice_tipos_periodos = obtener_tipos_periodos_indice(df_indice)
                    indice_tipo_periodo = st.selectbox(
                        "Tipo de período",
                        options=indice_tipos_periodos,
                        index=0 if indice_tipos_periodos else 0,
                        key="indice_tipo_periodo"
                    )
                
                # Filtro de período específico - CON ORDEN CRONOLÓGICO
                with col2:
                    indice_periodos_raw = obtener_periodos_especificos_indice(df_indice, indice_tipo_periodo)
                    indice_periodos = ordenar_periodos_cronologicamente(indice_periodos_raw)
                    indice_periodo = st.selectbox(
                        "Período específico",
                        options=indice_periodos,
                        index=len(indice_periodos)-1 if indice_periodos else 0,
                        key="indice_periodo_especifico"
                    )
                
                # Segunda fila de filtros - 2 columnas
                col3, col4 = st.columns(2)
                
                # Filtro de tipo de segmento
                with col3:
                    indice_tipos_segmento = obtener_tipos_segmentos_indice(df_indice, indice_tipo_periodo, indice_periodo)
                    indice_tipo_segmento = st.selectbox(
                        "Tipo de segmento",
                        options=indice_tipos_segmento,
                        index=0 if indice_tipos_segmento else 0,
                        key="indice_tipo_segmento"
                    )
                
                # Filtro de segmento específico
                with col4:
                    indice_segmentos = obtener_segmentos_indice(df_indice, indice_tipo_periodo, indice_periodo, indice_tipo_segmento)
                    indice_segmento = st.selectbox(
                        "Segmento",
                        options=indice_segmentos,
                        index=0 if indice_segmentos else 0,
                        key="indice_segmento"
                    )
            
            # Generar y mostrar el gráfico de índice ponderado
            fig_indice = grafico_indice_por_marcas(
                df_indice, 
                indice_tipo_periodo, 
                indice_periodo, 
                indice_tipo_segmento, 
                indice_segmento
            )
            
            if fig_indice:
                st.plotly_chart(fig_indice, use_container_width=True)
            else:
                st.warning("No hay datos del índice disponibles para los filtros seleccionados.")
            
            st.markdown("---")
            
            # -------------------------------------------------
            # Gráfico Evolutivo del Índice Ponderado
            # -------------------------------------------------
            st.subheader("Gráfico Evolutivo del Índice Ponderado")
            
            # Descripción del gráfico evolutivo
            st.markdown("""
            Esta sección muestra la evolución temporal del índice ponderado para las marcas seleccionadas.
            Se muestran los últimos 12 períodos disponibles.
            """)
            
            # Filtros para el gráfico evolutivo del índice
            evol_indice_container = st.container()
            
            with evol_indice_container:
                # Primera fila de filtros
                col1, col2 = st.columns(2)
                
                # Filtro de tipo de período
                with col1:
                    evol_indice_tipo_periodo = st.selectbox(
                        "Tipo de período",
                        options=indice_tipos_periodos,
                        index=0 if indice_tipos_periodos else 0,
                        key="evolucion_indice_tipo_periodo"
                    )
                
                # Filtro de tipo de segmento
                with col2:
                    evol_indice_tipos_segmento = obtener_tipos_segmentos_indice(
                        df_indice, evol_indice_tipo_periodo
                    )
                    evol_indice_tipo_segmento = st.selectbox(
                        "Tipo de segmento",
                        options=evol_indice_tipos_segmento,
                        index=0 if evol_indice_tipos_segmento else 0,
                        key="evolucion_indice_tipo_segmento"
                    )
                
                # Segunda fila de filtros
                col3, col4 = st.columns(2)
                
                # Filtro de segmento específico
                with col3:
                    evol_indice_segmentos = obtener_segmentos_indice(
                        df_indice, evol_indice_tipo_periodo, 
                        tipo_segmento=evol_indice_tipo_segmento
                    )
                    evol_indice_segmento = st.selectbox(
                        "Segmento",
                        options=evol_indice_segmentos,
                        index=0 if evol_indice_segmentos else 0,
                        key="evolucion_indice_segmento"
                    )
                
                # Selección de marcas (multiselect)
                with col4:
                    # Obtener todas las marcas disponibles en el dataset de índice
                    todas_marcas_indice = sorted(df_indice['MARCA'].unique()) if 'MARCA' in df_indice.columns else []
                    
                    # Preseleccionar Cenco Malls y Mallplaza si están disponibles
                    marcas_default_indice = []
                    if "Cenco Malls" in todas_marcas_indice:
                        marcas_default_indice.append("Cenco Malls")
                    if "Mallplaza" in todas_marcas_indice:
                        marcas_default_indice.append("Mallplaza")
                    
                    evol_indice_marcas = st.multiselect(
                        "Marcas a mostrar",
                        options=todas_marcas_indice,
                        default=marcas_default_indice,
                        key="evolucion_indice_marcas"
                    )
            
            # Si no se seleccionó ninguna marca, mostrar advertencia
            if not evol_indice_marcas:
                st.warning("Seleccione al menos una marca para mostrar el gráfico.")
            else:
                # Generar y mostrar el gráfico evolutivo del índice
                fig_evol_indice = grafico_evolucion_indice_marcas(
                    df_indice, 
                    evol_indice_tipo_periodo, 
                    evol_indice_tipo_segmento, 
                    evol_indice_segmento, 
                    evol_indice_marcas
                )
                
                if fig_evol_indice:
                    st.plotly_chart(fig_evol_indice, use_container_width=True)
                else:
                    st.warning("No hay suficientes datos disponibles para generar el gráfico evolutivo del índice con los filtros seleccionados.")

# Información sobre el dashboard
st.sidebar.markdown("---")
st.sidebar.info(
    """
    **Dashboard Cenco Malls**
    
    Desarrollado por Activa Research
    """
)