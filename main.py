import streamlit as st
from streamlit_option_menu import option_menu
from tools import Analyzer, Dataset, Folio

try:
    st.set_page_config(layout="wide", page_title="Analyzer")
except:
    print("Error")
    
PAGES_STYLE = """
<style> 
div[class^='block-container'] { padding-top: 2rem; } 
#MainMenu {visibility: hidden;} 
footer {visibility: hidden;} 
</style> """
st.markdown(PAGES_STYLE, unsafe_allow_html=True)

tab_bar = ['Analyzer', 'Dataset', 'Folio']

app = option_menu(
        menu_title=None,
        options=tab_bar,
        icons=[' ', ' ', ' '],
        menu_icon='cast',
        orientation="horizontal",
        default_index=0,
        styles={
            "container": {"padding": "20!important"},
            "icon": {"color": "orange", "font-size": "25px"}, 
            "nav-link": {"font-size": "20px", "text-align": "center", "margin":"1px"},
        }
    )

if app == "Analyzer":
    Analyzer.app()  
if app == "Dataset":
    Dataset.app()
if app == "Folio":
    Folio.app()