import streamlit as st

# Configuration de la page
st.set_page_config(
    page_title="Albion Online Auto-Tools",
    page_icon="🎮",
    layout="wide"
)

st.title("🎮 Albion Online - Auto Tools")

st.markdown("""
## Bienvenue!

Cet outil propose deux fonctionnalités d'automatisation pour Albion Online:

### 📦 Auto Sell (Page 1)
Automatise la vente d'objets au marché:
- Calibration des boutons
- Vente automatique avec ordre de vente -1
- Détection visuelle optionnelle
- Gestion popup premium

### 💰 Auto Loot (Page 2)
Automatise le loot des corps:
- Détection automatique des fenêtres de loot
- Shift+Clic sur tous les objets
- Scroll automatique
- Fermeture automatique

---

**Utilisez le menu latéral** (barre de gauche) pour naviguer entre les pages.

⚠️ **Avertissement**: L'utilisation d'outils d'automatisation peut être contraire aux conditions d'utilisation d'Albion Online. Utilisez à vos risques et périls.
""")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.header("📦 Auto Sell")
    st.markdown("""
    - Calibration facile
    - Vente rapide
    - Sans latence
    - Arrêt avec Q
    """)

with col2:
    st.header("💰 Auto Loot")
    st.markdown("""
    - Détection automatique
    - Loot instantané
    - Scroll intelligent
    - Mode surveillance
    """)
