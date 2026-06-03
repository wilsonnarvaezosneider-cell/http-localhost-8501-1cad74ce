import streamlit as st
import pandas as pd
import urllib.parse
import os

# Configuración de la página web
st.set_page_config(page_title="Catálogo Banana Boat", layout="wide")

st.title("☀️ Sistema de Catálogo y Pedidos - Banana Boat")
st.write("---")

# Función inteligente que busca el número de foto con cualquier extensión
def buscar_foto_local(numero):
    extensiones = ['.jpg', '.jpeg', '.png', '.webp', '.JPG', '.JPEG', '.PNG', '.WEBP']
    for ext in extensiones:
        ruta = f"fotos/{numero}{ext}"
        if os.path.exists(ruta):
            return ruta
    return None

@st.cache_data
def cargar_datos():
    archivo_csv = "BANANA.xlsx - Sheet1.csv"
    archivo_xlsx = "BANANA.xlsx"
    
    try:
        if os.path.exists(archivo_csv):
            df = pd.read_csv(archivo_csv)
        elif os.path.exists(archivo_xlsx):
            df = pd.read_excel(archivo_xlsx)
        else:
            st.error("No se encontró el archivo de datos.")
            return None
            
        catalog_df = df.iloc[4:, 5:].dropna(how='all')
        catalog_df.columns = catalog_df.iloc[0]
        catalog_df = catalog_df[1:].dropna(subset=['DESCRIPCION'])
        
        precios_por_orden = [23700, 23700, 53900, 55000]
        precios_ventas = []
        for i in range(len(catalog_df)):
            precios_ventas.append(precios_por_orden[i % len(precios_por_orden)])
            
        catalog_df['PRECIO_VENTA'] = precios_ventas
        catalog_df['UNIDADES'] = catalog_df['UNIDADES'].astype(float).astype(int)
        return catalog_df
        
    except Exception as e:
        st.error(f"Error al procesar los datos. Detalles: {e}")
        return None

inventario = cargar_datos()

if inventario is not None:
    WHATSAPP_NUMBER = "573015917579"

    if 'carrito' not in st.session_state:
        st.session_state.carrito = []

    st.subheader("🛍️ Productos Disponibles")
    col1, col2 = st.columns(2)

    for index, row in enumerate(inventario.iterrows()):
        idx, data = row
        columna_actual = col1 if index % 2 == 0 else col2
        
        with columna_actual:
            with st.container(border=True):
                img_col, txt_col = st.columns([1, 2])
                
                with img_col:
                    # Buscamos la foto usando la función inteligente
                    ruta_final_foto = buscar_foto_local(index + 1)
                    
                    if ruta_final_foto:
                        st.image(ruta_final_foto, use_container_width=True)
                    else:
                        st.error(f"Falta la foto número {index + 1} en la carpeta 'fotos'")
                
                with txt_col:
                    st.markdown(f"### {data['DESCRIPCION']}")
                    st.markdown(f"💰 **Precio Público:** `${data['PRECIO_VENTA']:,} COP`")
                    st.markdown(f"📦 **Disponibles en Bodega:** {data['UNIDADES']} uds")
                    
                    if st.button(f"🛒 Agregar al pedido", key=f"btn_{idx}"):
                        st.session_state.carrito.append(data['DESCRIPCION'])
                        st.toast(f"Agregado: {data['DESCRIPCION']}", icon="✅")

    # Barra lateral
    st.sidebar.header("🛒 Tu Pedido")
    if st.session_state.carrito:
        for item in st.session_state.carrito:
            st.sidebar.text(f"• {item}")
        
        mensaje_base = "¡Hola! Me interesa comprar los siguientes productos de tu catálogo:\n\n"
        for item in st.session_state.carrito:
            mensaje_base += f"• {item}\n"
            
        mensaje_codificado = urllib.parse.quote(mensaje_base)
        enlace_whatsapp = f"https://wa.me/{WHATSAPP_NUMBER}?text={mensaje_codificado}"
        
        st.sidebar.markdown("---")
        st.sidebar.markdown(f"[💬 **Enviar Pedido Directo a WhatsApp**]({enlace_whatsapp})", unsafe_allow_html=True)
        
        if st.sidebar.button("🗑️ Vaciar Carrito"):
            st.session_state.carrito = []
            st.rerun()
    else:
        st.sidebar.write("El carrito está vacío.")