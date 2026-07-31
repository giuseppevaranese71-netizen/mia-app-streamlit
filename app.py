import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd

# Impostazione layout della pagina (ottimizzato per Mobile e PC)
st.set_page_config(page_title="App Prova", layout="centered")

st.title("📱 App Prova")

# 1. Connessione sicura al Database (Google Sheets)
try:
    conn = st.connection("gsheets", type=GSheetsConnection)
    # Legge i dati esistenti. Se il foglio è vuoto, crea un DataFrame base
    df = conn.read(ttl="0d")  # ttl="0d" disabilita la cache per avere dati in tempo reale
except Exception:
    df = pd.DataFrame(columns=["Elementi"])

# Assicuriamoci che la colonna esista
if df.empty or "Elementi" not in df.columns:
    df = pd.DataFrame(columns=["Elementi"])

# 2. Interfaccia di Inserimento ed Eliminazione
nuovo_dato = st.text_input("Digita un testo:")

col1, col2 = st.columns(2)

with col1:
    if st.button("➕ Aggiungi", use_container_width=True):
        if nuovo_dato.strip() != "":
            # Aggiunge il record al DataFrame
            nuovo_record = pd.DataFrame({"Elementi": [nuovo_dato]})
            df = pd.concat([df, nuovo_record], ignore_index=True)
            # Salva sul foglio Google Cloud
            conn.update(data=df)
            st.success("Dato aggiunto!")
            st.rerun()
        else:
            st.warning("Inserisci del testo prima di aggiungere.")

with col2:
    if st.button("🗑️ Elimina", use_container_width=True):
        if nuovo_dato.strip() != "":
            if nuovo_dato in df["Elementi"].values:
                # Rimuove il record specifico
                df = df[df["Elementi"] != nuovo_dato]
                conn.update(data=df)
                st.success("Dato eliminato!")
                st.rerun()
            else:
                st.error("Elemento non trovato nel DB.")
        else:
            st.warning("Scrivi l'esatto testo da eliminare.")

st.markdown("---")

# 3. Pulsante di Visualizzazione con area di testo e Scrollbar (Abilitato CTRL+C)
if st.button("👁️ Visualizza", use_container_width=True):
    if not df.empty:
        # Unisce tutti gli elementi del DB separandoli da un a capo
        testo_db = "\n".join(df["Elementi"].astype(str).tolist())
        
        # Genera una casella di testo nativa con scrollbar automatica.
        # Il componente text_area di Streamlit permette nativamente il CTRL+C (o copia da mobile)
        st.text_area(
            label="Contenuto del Database:",
            value=testo_db,
            height=250,  # Altezza fissa per attivare la scrollbar se i dati aumentano
            disabled=False  # Lasciato abilitato così da poter selezionare e copiare facilmente
        )
    else:
        st.info("Il Database è attualmente vuoto.")
