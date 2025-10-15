import streamlit as st
import pandas as pd
import os
import base64
import zipfile
from datetime import datetime
from io import BytesIO

# ========================= CONFIGURACIÓN ========================= #
st.set_page_config(page_title="Gestión de Viáticos y Anticipos", layout="wide")

DATA_DIR = "data_viaticos"
FILES_DIR = os.path.join(DATA_DIR, "archivos")
os.makedirs(FILES_DIR, exist_ok=True)

VIATICOS_PATH = os.path.join(DATA_DIR, "registros_viaticos.csv")
ANTICIPOS_PATH = os.path.join(DATA_DIR, "registros_anticipos.csv")

# Inicializar bases de datos
if not os.path.exists(VIATICOS_PATH):
    columnas_viaticos = [
        'TipoViatico', 'LineaNegocio', 'ZonaUbicacion', 'Solicitante', 'Cedula', 'CentroCostos', 'FechaSolicitud',
        'FechaInicio', 'FechaFinal', 'CiudadOrigen', 'CiudadDestino', 'Actividad', 'FuncionarioConsignar',
        'EntidadBancaria', 'TipoCuenta', 'NumeroCuenta', 'DineroEntregado', 'NumeroAnticipo', 'CorreoFuncionario',
        'Observaciones', 'Concepto', 'FechaConcepto', 'Valor', 'Archivo', 'Guardado_en'
    ]
    pd.DataFrame(columns=columnas_viaticos).to_csv(VIATICOS_PATH, index=False)

if not os.path.exists(ANTICIPOS_PATH):
    columnas_anticipos = [
        'Solicitante', 'Cedula', 'FechaSolicitud', 'MontoSolicitado', 'Motivo', 'Estado', 'AprobadoPor', 'FechaAprobacion'
    ]
    pd.DataFrame(columns=columnas_anticipos).to_csv(ANTICIPOS_PATH, index=False)

# ========================= MENÚ LATERAL ========================= #
menu = st.sidebar.radio("Navegación", ["Formulario Viáticos", "Formulario Anticipos", "Panel administrador"])

# ========================= FORMULARIO VIÁTICOS ========================= #
if menu == "Formulario Viáticos":
    st.title("📤 Formulario Maestro de Viáticos")

    tipo_viatico = st.selectbox("Tipo de Viático", ["Gestión Comercial", "Relaciones Públicas"])

    st.subheader("📋 Encabezado de solicitud")
    c1, c2 = st.columns(2)
    linea_negocio = c1.text_input("Línea de Negocio")
    zona_ubicacion = c2.text_input("Zona / Ubicación", value="Bucaramanga")

    c3, c4 = st.columns(2)
    solicitante = c3.text_input("Solicitante")
    cedula = c4.text_input("Cédula de Ciudadanía")

    c5, c6 = st.columns(2)
    centro_costos = c5.text_input("Centro de Costos")
    fecha_solicitud = c6.date_input("Fecha de Solicitud", value=datetime.today())

    c7, c8 = st.columns(2)
    fecha_inicio = c7.date_input("Fecha Inicio")
    fecha_final = c8.date_input("Fecha Final")

    c9, c10 = st.columns(2)
    ciudad_origen = c9.text_input("Ciudad Origen")
    ciudad_destino = c10.text_input("Ciudad Destino")

    actividad = st.text_area("Actividad a realizar")

    st.divider()
    st.subheader("💰 Información bancaria y anticipo")
    c11, c12 = st.columns(2)
    funcionario_consignar = c11.text_input("Funcionario a Consignar Dinero")
    entidad_bancaria = c12.text_input("Entidad Bancaria")

    c13, c14, c15 = st.columns(3)
    tipo_cuenta = c13.selectbox("Tipo de Cuenta", ["Ahorros", "Corriente"])
    numero_cuenta = c14.text_input("Número de Cuenta")
    dinero_entregado = c15.number_input("Dinero Entregado", min_value=0.0, step=1000.0)

    numero_anticipo = st.text_input("Número de Anticipo")

    correo_funcionario = st.text_input("Correo del Funcionario (retroalimentación recibido)")
    observaciones = st.text_area("Observaciones")

    st.divider()
    st.subheader("🧾 Conceptos de Viáticos")

    if 'conceptos' not in st.session_state:
        st.session_state.conceptos = []

    def agregar_concepto():
        st.session_state.conceptos.append({'concepto': '', 'fecha': datetime.today().date(), 'valor': 0.0, 'archivo': None})

    st.button("+ Agregar concepto", on_click=agregar_concepto)

    for i, concepto in enumerate(st.session_state.conceptos):
        with st.expander(f"Concepto #{i+1}"):
            c1, c2 = st.columns(2)
            concepto['concepto'] = c1.text_input("Concepto", key=f"concepto_{i}")
            concepto['fecha'] = c2.date_input("Fecha de Concepto", value=concepto['fecha'], key=f"fecha_{i}")

            c3, c4 = st.columns([1, 2])
            concepto['valor'] = c3.number_input("Valor", min_value=0.0, key=f"valor_{i}")
            concepto['archivo'] = c4.file_uploader("Adjuntar Soporte (PDF, JPG, PNG)", key=f"archivo_{i}")

            eliminar = st.button(f"🗑️ Eliminar concepto #{i+1}", key=f"eliminar_{i}")
            if eliminar:
                st.session_state.conceptos.pop(i)
                st.experimental_rerun()

    if st.button("📨 Enviar solicitud completa"):
        if not solicitante or not cedula or not correo_funcionario:
            st.warning("⚠️ Por favor completa los campos obligatorios del encabezado.")
        elif not st.session_state.conceptos:
            st.warning("⚠️ Debes agregar al menos un concepto.")
        else:
            registros = []
            for concepto in st.session_state.conceptos:
                if concepto['archivo'] is None:
                    st.error(f"Falta el archivo en el concepto '{concepto['concepto']}'.")
                    st.stop()

                fecha_concepto = concepto['fecha'].strftime('%Y-%m-%d')
                nombre_archivo = f"{solicitante.replace(' ', '_')}_{concepto['concepto'].upper()}_{fecha_concepto}"
                extension = concepto['archivo'].name.split('.')[-1]
                ruta_guardado = os.path.join(FILES_DIR, f"{nombre_archivo}.{extension}")

                with open(ruta_guardado, 'wb') as f:
                    f.write(concepto['archivo'].getbuffer())

                registros.append({
                    'TipoViatico': tipo_viatico,
                    'LineaNegocio': linea_negocio,
                    'ZonaUbicacion': zona_ubicacion,
                    'Solicitante': solicitante,
                    'Cedula': cedula,
                    'CentroCostos': centro_costos,
                    'FechaSolicitud': fecha_solicitud.strftime('%Y-%m-%d'),
                    'FechaInicio': fecha_inicio.strftime('%Y-%m-%d'),
                    'FechaFinal': fecha_final.strftime('%Y-%m-%d'),
                    'CiudadOrigen': ciudad_origen,
                    'CiudadDestino': ciudad_destino,
                    'Actividad': actividad,
                    'FuncionarioConsignar': funcionario_consignar,
                    'EntidadBancaria': entidad_bancaria,
                    'TipoCuenta': tipo_cuenta,
                    'NumeroCuenta': numero_cuenta,
                    'DineroEntregado': dinero_entregado,
                    'NumeroAnticipo': numero_anticipo,
                    'CorreoFuncionario': correo_funcionario,
                    'Observaciones': observaciones,
                    'Concepto': concepto['concepto'],
                    'FechaConcepto': fecha_concepto,
                    'Valor': concepto['valor'],
                    'Archivo': ruta_guardado,
                    'Guardado_en': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })

            df_existente = pd.read_csv(VIATICOS_PATH)
            df_final = pd.concat([df_existente, pd.DataFrame(registros)], ignore_index=True)
            df_final.to_csv(VIATICOS_PATH, index=False)

            st.success("✅ Solicitud de viáticos enviada y guardada localmente.")
            st.balloons()
            st.session_state.conceptos = []

# ========================= FORMULARIO ANTICIPOS ========================= #
if menu == "Formulario Anticipos":
    st.title("💸 Solicitud de Anticipo")

    solicitante = st.text_input("Solicitante")
    cedula = st.text_input("Cédula")
    fecha_solicitud = st.date_input("Fecha de Solicitud", value=datetime.today())
    monto = st.number_input("Monto Solicitado", min_value=0.0, step=10000.0)
    motivo = st.text_area("Motivo del Anticipo")

    if st.button("📨 Enviar Solicitud de Anticipo"):
        registro = pd.DataFrame([{ 
            'Solicitante': solicitante, 
            'Cedula': cedula,
            'FechaSolicitud': fecha_solicitud.strftime('%Y-%m-%d'),
            'MontoSolicitado': monto, 
            'Motivo': motivo,
            'Estado': 'Pendiente',
            'AprobadoPor': '',
            'FechaAprobacion': ''
        }])

        df_existente = pd.read_csv(ANTICIPOS_PATH)
        df_final = pd.concat([df_existente, registro], ignore_index=True)
        df_final.to_csv(ANTICIPOS_PATH, index=False)

        st.success("✅ Solicitud de anticipo enviada y guardada localmente.")
        st.balloons()

# ========================= PANEL ADMINISTRADOR ========================= #
if menu == "Panel administrador":
    st.title("🔒 Acceso restringido")
    clave_correcta = "admin123"
    clave = st.text_input("Ingresa la clave de administrador", type="password")

    if clave == clave_correcta:
        st.success("Acceso concedido ✅")
        admin_nombre = st.text_input("👤 Nombre del Administrador")
        if admin_nombre:
            st.markdown(f"### Bienvenido, **{admin_nombre}** 👋")

        st.subheader("📊 Tablas de Registros")
        vista = st.radio("Ver tabla de:", ["Viáticos", "Anticipos"])

        fecha_actual = datetime.now().strftime('%Y-%m-%d')

        if vista == "Viáticos" and os.path.exists(VIATICOS_PATH):
            df = pd.read_csv(VIATICOS_PATH)
            df_sin_archivo = df.drop(columns=['Archivo'], errors='ignore')
            st.dataframe(df_sin_archivo, use_container_width=True)

            excel_buffer = BytesIO()
            with pd.ExcelWriter(excel_buffer, engine='xlsxwriter') as writer:
                df_sin_archivo.to_excel(writer, index=False, sheet_name='Viaticos')
            st.download_button(
                label="⬇️ Descargar tabla de Viáticos en Excel",
                data=excel_buffer.getvalue(),
                file_name=f"viaticos_{fecha_actual}.xlsx",
                mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )

            zip_buffer = BytesIO()
            with zipfile.ZipFile(zip_buffer, 'w') as zipf:
                for ruta in df['Archivo']:
                    if isinstance(ruta, str) and os.path.exists(ruta):
                        zipf.write(ruta, arcname=os.path.basename(ruta))

            st.download_button(
                label="🗂️ Descargar soportes (ZIP)",
                data=zip_buffer.getvalue(),
                file_name=f"soportes_viaticos_{fecha_actual}.zip",
                mime='application/zip'
            )

        elif vista == "Anticipos" and os.path.exists(ANTICIPOS_PATH):
            df = pd.read_csv(ANTICIPOS_PATH)
            estados_editables = []
            for i in range(len(df)):
                nuevo_estado = st.selectbox(f"Estado #{i+1} ({df['Solicitante'][i]})", ["Pendiente", "Aprobado", "Rechazado"], index=["Pendiente", "Aprobado", "Rechazado"].index(df['Estado'][i]), key=f"estado_{i}")
                estados_editables.append(nuevo_estado)

            if st.button("💾 Guardar cambios"):
                for i, estado in enumerate(estados_editables):
                    df.loc[i, 'Estado'] = estado
                    if estado in ["Aprobado", "Rechazado"]:
                        df.loc[i, 'AprobadoPor'] = admin_nombre
                        df.loc[i, 'FechaAprobacion'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                df.to_csv(ANTICIPOS_PATH, index=False)
                st.success("✅ Cambios guardados correctamente.")
                st.balloons()

            excel_buffer = BytesIO()
            with pd.ExcelWriter(excel_buffer, engine='xlsxwriter') as writer:
                df.to_excel(writer, index=False, sheet_name='Anticipos')
            st.download_button(
                label="⬇️ Descargar tabla de Anticipos en Excel",
                data=excel_buffer.getvalue(),
                file_name=f"anticipos_{fecha_actual}.xlsx",
                mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )

    elif clave:
        st.error("❌ Clave incorrecta. Intenta nuevamente.")