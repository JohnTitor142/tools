import streamlit as st
import pyautogui as pg
import cv2
import numpy as np
import time
import threading
from pathlib import Path
import logging
import keyboard

# Import des utilitaires
from utils import (
    CoordinatesManager,
    TemplateManager,
    ButtonDetector,
    AutoClicker,
    ButtonConfig,
    countdown
)
from profiles_manager import ProfileManager

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration de la page Streamlit
st.set_page_config(
    page_title="Auto Sell Albion Online",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Style CSS personnalisé
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stButton>button {
        width: 100%;
        height: 60px;
        font-size: 18px;
        font-weight: bold;
        border-radius: 10px;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 5px 15px rgba(0,0,0,0.3);
    }
    .success-box {
        background-color: #1e4620;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #4CAF50;
    }
    .warning-box {
        background-color: #4a3c0a;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #FF9800;
    }
    .info-box {
        background-color: #0a2540;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #2196F3;
    }
    </style>
""", unsafe_allow_html=True)

# Initialisation des variables de session
if 'click_coords' not in st.session_state:
    st.session_state.click_coords = {
        'item': None,
        'sell_order': None,
        'minus_one': None,
        'confirm': None
    }

if 'button_templates' not in st.session_state:
    st.session_state.button_templates = {}

if 'running' not in st.session_state:
    st.session_state.running = False

if 'stop_requested' not in st.session_state:
    st.session_state.stop_requested = False

if 'loop_count' not in st.session_state:
    st.session_state.loop_count = 0

if 'calibration_mode' not in st.session_state:
    st.session_state.calibration_mode = None

# Chemins des fichiers
COORDS_FILE = Path("coordinates.json")
TEMPLATES_DIR = Path("button_templates")

# Initialisation des managers
coords_manager = CoordinatesManager(COORDS_FILE)
template_manager = TemplateManager(TEMPLATES_DIR)
profile_manager = ProfileManager()

# Configuration des boutons
BUTTON_CONFIGS = {
    'item': ButtonConfig(
        name='item',
        template_width=120,
        template_height=50,
        description="Bouton VENDRE du premier objet"
    ),
    'sell_order': ButtonConfig(
        name='sell_order',
        template_width=120,
        template_height=50,
        description="Bouton ORDRE DE VENTE"
    ),
    'minus_one': ButtonConfig(
        name='minus_one',
        template_width=80,
        template_height=40,
        description="Bouton -1 (diminuer le prix)"
    ),
    'confirm': ButtonConfig(
        name='confirm',
        template_width=120,
        template_height=50,
        description="Bouton VENDRE final (confirmation)"
    )
}


def load_coordinates():
    """Charge les coordonnées depuis un fichier JSON"""
    coords = coords_manager.load()
    if coords:
        st.session_state.click_coords = coords
        return True
    return False


def save_coordinates():
    """Sauvegarde les coordonnées dans un fichier JSON"""
    coords_manager.save(st.session_state.click_coords)


def close_premium_popup():
    """
    Ferme la popup de publicité premium (pour joueurs non-premium)
    en appuyant sur Échap
    """
    try:
        pg.press('esc')
        logger.info("Popup premium fermée (ESC)")
        time.sleep(0.3)
        return True
    except Exception as e:
        logger.error(f"Erreur lors de la fermeture de la popup: {e}")
        return False


def auto_sell_cycle(auto_clicker, confidence, is_first_sale=False, close_popup=False):
    """
    Exécute un cycle complet de vente
    
    Args:
        auto_clicker: Instance de AutoClicker
        confidence: Seuil de confiance pour la détection
        is_first_sale: Si True, c'est la première vente de la session
        close_popup: Si True, ferme la popup premium après la première vente
    """
    sequence = ['item', 'sell_order', 'minus_one', 'confirm']
    
    for button_name in sequence:
        if st.session_state.stop_requested:
            return False
        
        success = auto_clicker.click_button(button_name, confidence=confidence)
        if not success:
            logger.warning(f"Échec du clic sur '{button_name}'")
            return False
        
        # Après le clic sur "confirm" de la première vente, fermer la popup si activé
        if button_name == 'confirm' and is_first_sale and close_popup:
            logger.info("Première vente détectée, attente de la popup premium...")
            time.sleep(0.5)
            close_premium_popup()
    
    return True


def run_auto_sell(max_loops=48, confidence=0.7, use_detection=True, close_premium_popup_enabled=True):
    """
    Exécute la boucle d'auto-vente
    
    Args:
        max_loops: Nombre maximum de cycles
        confidence: Seuil de confiance pour la détection
        use_detection: Si True, utilise la détection visuelle
        close_premium_popup_enabled: Si True, ferme automatiquement la popup premium
    """
    st.session_state.running = True
    st.session_state.stop_requested = False
    st.session_state.loop_count = 0
    
    # Créer l'auto-clicker
    auto_clicker = AutoClicker(
        coords_manager=coords_manager,
        template_manager=template_manager,
        use_detection=use_detection,
        default_confidence=confidence
    )
    
    # Configurer le listener de la touche Q
    def on_q_press(event):
        if event.name.lower() == 'q':
            st.session_state.stop_requested = True
            logger.info("Touche Q pressée - Arrêt demandé")
    
    keyboard.on_press(on_q_press)
    
    logger.info(f"Démarrage de l'auto-vente (max: {max_loops}, confidence: {confidence}, popup: {close_premium_popup_enabled})")
    logger.info("Appuyez sur Q pour arrêter à tout moment")
    
    try:
        # Premier cycle (peut avoir la popup premium)
        if not auto_sell_cycle(auto_clicker, confidence, is_first_sale=True, close_popup=close_premium_popup_enabled):
            st.session_state.running = False
            return
        
        # Boucles suivantes (pas de popup)
        for i in range(max_loops - 1):
            if st.session_state.stop_requested:
                logger.info("Arrêt demandé par l'utilisateur")
                break
            
            st.session_state.loop_count = i + 1
            
            success = auto_sell_cycle(auto_clicker, confidence, is_first_sale=False, close_popup=False)
            if not success:
                logger.warning(f"Échec à la boucle {i + 1}")
                break
        
        logger.info(f"Auto-vente terminée ({st.session_state.loop_count} cycles)")
    finally:
        keyboard.unhook_all()
        st.session_state.running = False


# Interface principale
st.title("🛒 Auto Sell Albion Online")
st.markdown("###Calibrer (ou importer profil) avant lancement")

# Sidebar pour la configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Section Profils
    with st.expander("💾 Gestion des profils", expanded=False):
        st.subheader("Profils disponibles")
        
        profiles = profile_manager.list_profiles()
        if profiles:
            for profile in profiles:
                col_p1, col_p2, col_p3 = st.columns([2, 1, 1])
                with col_p1:
                    st.write(f"**{profile['name']}**")
                with col_p2:
                    if st.button("📥", key=f"load_{profile['name']}"):
                        if profile_manager.load_profile(profile['name']):
                            load_coordinates()
                            st.success(f"Profil '{profile['name']}' chargé!")
                            st.rerun()
                        else:
                            st.error("Échec du chargement")
                with col_p3:
                    if st.button("🗑️", key=f"delete_{profile['name']}"):
                        if profile_manager.delete_profile(profile['name']):
                            st.success("Profil supprimé")
                            st.rerun()
        else:
            st.info("Aucun profil sauvegardé")
        
        st.divider()
        
        # Sauvegarder le profil actuel
        new_profile_name = st.text_input("Nom du nouveau profil", key="new_profile")
        if st.button("💾 Sauvegarder profil actuel", use_container_width=True):
            if new_profile_name:
                if profile_manager.save_profile(new_profile_name):
                    st.success(f"Profil '{new_profile_name}' sauvegardé!")
                    st.rerun()
                else:
                    st.error("Échec de la sauvegarde")
            else:
                st.warning("Veuillez entrer un nom")
    
    st.divider()
    
    # Charger les coordonnées
    if st.button("📂 Charger coordonnées"):
        if load_coordinates():
            st.success("✅ Coordonnées chargées!")
        else:
            st.warning("⚠️ Fichier non trouvé")
    
    st.divider()
    
    # Paramètres
    st.subheader("Paramètres")
    max_loops = st.number_input("Nombre de boucles max", min_value=1, max_value=100, value=48)
    confidence = st.slider("Confiance de détection", min_value=0.5, max_value=0.95, value=0.7, step=0.05)
    use_detection = st.checkbox("Utiliser la détection visuelle", value=False)
    
    # Gestion de la popup premium
    close_popup = st.checkbox(
        "Fermer popup premium (1ère vente)", 
        value=False,
        help="Pour les joueurs non-premium: ferme automatiquement la publicité qui apparaît après la première vente"
    )
    
    if not use_detection:
        st.info("Mode coordonnées fixes uniquement")
    
    if close_popup:
        st.info("💡 La popup premium sera fermée automatiquement (ESC)")
    
    st.divider()
    
    # Informations
    st.subheader("📊 État")
    if st.session_state.running:
        st.info(f"🔄 En cours: {st.session_state.loop_count}/{max_loops}")
        progress = st.session_state.loop_count / max_loops
        st.progress(progress)
    else:
        st.success("✅ Prêt")
    
    st.divider()
    
    # Statistiques
    st.subheader("📈 Statistiques")
    total_loops = st.session_state.get('total_loops', 0)
    st.metric("Total de cycles", total_loops)
    
    if st.button("🔄 Réinitialiser stats"):
        st.session_state.total_loops = 0
        st.rerun()

# Colonnes principales
col1, col2 = st.columns([2, 1])

with col1:
    st.header("🎯 Actions principales")
    
    # Bouton principal
    if not st.session_state.running:
        if st.button("🚀 DÉMARRER AUTO-VENTE", type="primary", use_container_width=True):
            # Vérifier que la calibration a été faite
            if all(v is not None for v in st.session_state.click_coords.values()):
                thread = threading.Thread(target=run_auto_sell, args=(max_loops, confidence, use_detection, close_popup))
                thread.daemon = True
                thread.start()
                st.rerun()
            else:
                st.error("❌ Veuillez d'abord calibrer tous les boutons!")
    else:
        if st.button("🛑 ARRÊTER", type="secondary", use_container_width=True):
            st.session_state.stop_requested = True
            st.rerun()
        
        st.info("💡 Appuyez sur **Q** pour arrêter à tout moment")
    
    st.divider()
    
    # Section calibration
    st.header("🎯 Calibration des boutons")
    
    st.markdown("""
        <div class="info-box">
        <h4>📋 Instructions de calibration</h4>
        <ol>
            <li>Cliquez sur "Calibrer" pour chaque bouton</li>
            <li>Vous avez 5 secondes pour positionner votre souris</li>
            <li>Le système capture automatiquement la région du bouton</li>
            <li>Les templates sont utilisés pour détecter les boutons automatiquement</li>
        </ol>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Boutons de calibration
    cal_col1, cal_col2 = st.columns(2)
    
    with cal_col1:
        if st.button("1️⃣ Calibrer ITEM (Vendre)", use_container_width=True):
            config = BUTTON_CONFIGS['item']
            st.info(f"⏱️ {config.description} (5 secondes)...")
            time.sleep(5)
            x, y = pg.position()
            st.session_state.click_coords['item'] = (x, y)
            template_manager.save_template('item', x, y, 
                                          width=config.template_width, 
                                          height=config.template_height)
            save_coordinates()
            st.success(f"✅ Item calibré: ({x}, {y})")
            st.rerun()
        
        if st.button("3️⃣ Calibrer MINUS ONE (-1)", use_container_width=True):
            config = BUTTON_CONFIGS['minus_one']
            st.info(f"⏱️ {config.description} (5 secondes)...")
            time.sleep(5)
            x, y = pg.position()
            st.session_state.click_coords['minus_one'] = (x, y)
            template_manager.save_template('minus_one', x, y,
                                          width=config.template_width,
                                          height=config.template_height)
            save_coordinates()
            st.success(f"✅ Minus One calibré: ({x}, {y})")
            st.rerun()
    
    with cal_col2:
        if st.button("2️⃣ Calibrer SELL ORDER", use_container_width=True):
            config = BUTTON_CONFIGS['sell_order']
            st.info(f"⏱️ {config.description} (5 secondes)...")
            time.sleep(5)
            x, y = pg.position()
            st.session_state.click_coords['sell_order'] = (x, y)
            template_manager.save_template('sell_order', x, y,
                                          width=config.template_width,
                                          height=config.template_height)
            save_coordinates()
            st.success(f"✅ Sell Order calibré: ({x}, {y})")
            st.rerun()
        
        if st.button("4️⃣ Calibrer CONFIRM (Vendre)", use_container_width=True):
            config = BUTTON_CONFIGS['confirm']
            st.info(f"⏱️ {config.description} (5 secondes)...")
            time.sleep(5)
            x, y = pg.position()
            st.session_state.click_coords['confirm'] = (x, y)
            template_manager.save_template('confirm', x, y,
                                          width=config.template_width,
                                          height=config.template_height)
            save_coordinates()
            st.success(f"✅ Confirm calibré: ({x}, {y})")
            st.rerun()

with col2:
    st.header("📍 Coordonnées actuelles")
    
    # Afficher les coordonnées
    for name, coords in st.session_state.click_coords.items():
        if coords:
            st.markdown(f"""
                <div class="success-box">
                <strong>{name.upper()}</strong><br>
                📍 X: {coords[0]}, Y: {coords[1]}
                </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
        else:
            st.markdown(f"""
                <div class="warning-box">
                <strong>{name.upper()}</strong><br>
                ⚠️ Non calibré
                </div>
            """, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
    
    st.divider()
    
    # Templates disponibles
    st.subheader("🖼️ Templates capturés")
    template_files = template_manager.list_templates()
    if template_files:
        for template_file in template_files:
            col_a, col_b = st.columns([3, 1])
            with col_a:
                st.markdown(f"✅ {template_file.stem}")
            with col_b:
                if st.button("🗑️", key=f"del_{template_file.stem}"):
                    template_manager.delete_template(template_file.stem)
                    st.rerun()
    else:
        st.info("Aucun template capturé")

# Section débogage
with st.expander("🔧 Outils de débogage"):
    st.subheader("Visualisation de la détection")
    
    debug_button = st.selectbox(
        "Sélectionner un bouton à tester",
        ["item", "sell_order", "minus_one", "confirm"]
    )
    
    if st.button("🔍 Tester la détection", key="debug"):
        template_path = template_manager.get_template_path(debug_button)
        if template_path:
            template = cv2.imread(str(template_path))
            img = ButtonDetector.visualize_detection(template, confidence=confidence)
            st.image(img, caption=f"Détection de '{debug_button}'", use_container_width=True)
        else:
            st.error("❌ Template non trouvé")
    
    st.divider()
    
    st.subheader("Capture d'écran")
    if st.button("📸 Capturer écran actuel"):
        screen = ButtonDetector.capture_screen()
        st.image(cv2.cvtColor(screen, cv2.COLOR_BGR2RGB), caption="Écran actuel", use_container_width=True)
    
    st.divider()
    
    st.subheader("Logs")
    if st.button("📋 Afficher les logs"):
        st.info("Consultez la console/terminal pour les logs détaillés")

# Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #888;">
    <p>💡 <strong>Astuce:</strong> Utilisez la touche 'Q' pour arrêter manuellement le programme</p>
    <p>⚡ Système de détection visuelle avec fallback sur coordonnées fixes</p>
    </div>
""", unsafe_allow_html=True)
