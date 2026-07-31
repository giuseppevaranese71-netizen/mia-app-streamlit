import streamlit as st
import gspread
import pandas as pd

# Impostazione layout della pagina
st.set_page_config(page_title="App Prova", layout="centered")

st.title("📱 App Prova")

# Recuperiamo l'URL dai Secrets di Streamlit
try:
    sheet_url = st.secrets["connections"]["gsheets"]["spreadsheet"]
except Exception:
    st.error("Errore: URL del foglio non trovato nei Secrets!")
    st.stop()

# Connessione immediata e senza chiavi tramite gspread sfruttando il link pubblico (Editor)
try:
    # Autenticazione anonima per fogli con link pubblico "Editor"
    gc = gspread.oauth_from_dict({}) if False else gspread.public_api()
    # Apriamo il foglio tramite URL
    sh = gc.open_by_url(sheet_url)
    worksheet = sh.get_worksheet(0) # Seleziona il primo foglio
    
    # Leggiamo i dati esistenti
    records = worksheet.get_all_records()
    df = pd.DataFrame(records)
    if df.empty:
        df = pd.DataFrame(columns=["Elementi"])
except Exception as e:
    # Se fallisce l'accesso pubblico nativo, proviamo a usare le credenziali predefinite di gspread
    try:
        # Streamlit cloud ha gspread pre-autenticato se configurato come share pubblico
        gc = gspread.public_api()
        sh = gc.open_by_url(sheet_url)
        worksheet = sh.get_worksheet(0)
        records = worksheet.get_all_values()
        if len(records) > 0:
            df = pd.DataFrame(records[1:], columns=records[0])
        else:
            df = pd.DataFrame(columns=["Elementi"])
    except Exception:
        st.error("Impossibile connettersi al foglio Google. Verifica che l'accesso sia impostato su 'Chiunque abbia il link può modificare'.")
        st.stop()

# Assicuriamoci che la colonna esista nell'interfaccia
if "Elementi" not in df.columns:
    df = pd.DataFrame(columns=["Elementi"])

# Interfaccia grafica
nuovo_dato = st.text_input("Digita un testo:")

col1, col2 = st.columns(2)

with col1:
    if st.button("➕ Aggiungi", use_container_width=True):
        if nuovo_dato.strip() != "":
            # Con gspread basta fare un append della riga direttamente nel foglio
            try:
                worksheet.append_row([nuovo_dato])
                st.success("Dato aggiunto!")
                st.rerun()
            except Exception as ex:
                st.error(f"Errore durante l'aggiunta. Assicurati che il foglio sia condiviso come 'Editor'. Dettaglio: {ex}")
        else:
            st.warning("Inserisci del testo prima di aggiungere.")

with col2:
    if st.button("🗑️ Elimina", use_container_width=True):
        if nuovo_dato.strip() != "":
            try:
                # Recupera tutti i valori della prima colonna
                valori_colonna = worksheet.col_values(1)
                if nuovo_dato in valori_colonna:
                    # Trova l'indice della riga (gspread usa indici che partono da 1)
                    riga_da_eliminare = valori_colonna.index(nuovo_dato) + 1
                    worksheet.delete_rows(riga_da_eliminare)
                    st.success("Dato eliminato!")
                    st.rerun()
                else:
                    st.error("Elemento non trovato nel DB.")
            except Exception as ex:
                st.error(f"Errore durante l'eliminazione: {ex}")
        else:
            st.warning("Scrivi l'esatto testo da eliminare.")

st.markdown("---")

# Pulsante di Visualizzazione con area di testo e Scrollbar (Abilitato CTRL+C)
if st.button("👁️ Visualizza", use_container_width=True):
    try:
        # Rileggiamo i dati aggiornati per la visualizzazione
        valori_aggiornati = worksheet.col_values(1)
        # Rimuoviamo l'intestazione "Elementi" dalla visualizzazione se presente nella prima riga
        if valori_aggiornati and valori_aggiornati[0] == "Elementi":
            valori_aggiornati = valori_aggiornati[1:]
            
        if valori_aggiornati:
            testo_db = "\n".join(valori_aggiornati)
            st.text_area(
                label="Contenuto del Database:",
                value=testo_db,
                height=250,
                disabled=False
            )
        else:
            st.info("Il Database è attualmente vuoto.")
    except Exception as ex:
        st.error(f"Errore durante la lettura: {ex}")
