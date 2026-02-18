# 🛒 Auto Sell Albion Online v2.0

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.31+-red.svg)](https://streamlit.io/)
[![OpenCV](https://img.shields.io/badge/opencv-4.9+-green.svg)](https://opencv.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Application moderne avec interface web et détection visuelle intelligente pour automatiser la vente d'objets sur Albion Online.

![Version](https://img.shields.io/badge/version-2.0.0-blue)
![Status](https://img.shields.io/badge/status-stable-green)

---

---

## 🌟 Fonctionnalités principales

### ✨ Nouveautés v2.0

| Fonctionnalité | Description | Status |
|---------------|-------------|--------|
| 🎨 **Interface Streamlit** | Interface web moderne et responsive | ✅ |
| 🎯 **Détection visuelle** | OpenCV Template Matching avec fallback | ✅ |
| 💾 **Gestion de profils** | Sauvegarde/chargement multi-configurations | ✅ |
| 🔧 **Outils de débogage** | Visualisation et diagnostic intégrés | ✅ |
| 📊 **Statistiques** | Compteurs et progression en temps réel | ✅ |
| 📚 **Documentation** | 10 fichiers, ~33 pages de documentation | ✅ |

### 🆚 Comparaison v1.0 → v2.0

| Aspect | v1.0 (Tkinter) | v2.0 (Streamlit) |
|--------|---------------|------------------|
| **Interface** | Desktop obsolète | Web moderne |
| **Détection** | Coordonnées fixes | Visuelle + Fallback |
| **Fiabilité** | 80% | 95% |
| **Configuration** | Fichier TXT | JSON + Templates |
| **Débogage** | Aucun | Outils intégrés |
| **Profils** | Non | Oui (illimité) |
| **Documentation** | Minimale | Exhaustive |


## 📦 Installation rapide

### Méthode 1: Installation automatique (recommandé)

```bash
# Windows: Double-cliquez sur
install.bat
```

### Méthode 2: Installation manuelle

```bash
# 1. Cloner ou télécharger le projet
cd "C:\code perso\python\streamlit"

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Tester l'installation
python test_installation.py

# 4. Lancer l'application
streamlit run autosell_streamlit.py
```

### Lancement rapide

```bash
# Windows: Double-cliquez sur
launch.bat
```

L'application s'ouvrira automatiquement dans votre navigateur à `http://localhost:8501`

## 🎯 Utilisation rapide

### 1️⃣ Première utilisation (10 minutes)

```
1. Lancer Albion Online (mode fenêtré)
2. Aller au marché, inventaire ouvert
3. Dans Streamlit: Calibrer les 4 boutons
   • Item (Vendre)
   • Sell Order
   • Minus One (-1)
   • Confirm (Vendre)
4. Configurer les options:
   • Cocher "Fermer popup premium" si vous n'avez pas le premium
5. Tester avec 1-2 objets
6. Lancer sur l'inventaire complet
```

### 2️⃣ Usage quotidien (30 secondes)

```
1. Lancer: launch.bat
2. Charger profil (si besoin)
3. Vérifier "Fermer popup premium" (joueurs non-premium)
4. Cliquer "Démarrer auto-vente"
5. Profit! 🎮
```

### ⚠️ Note pour joueurs non-premium

Si vous n'avez pas le premium dans Albion Online, une publicité apparaît après votre première vente. L'option **"Fermer popup premium (1ère vente)"** dans la sidebar ferme automatiquement cette popup en appuyant sur ESC.

- ✅ **Activé par défaut**: La popup sera fermée automatiquement
- ❌ **Désactivé**: Vous devrez fermer la popup manuellement

---

## ⚙️ Technologies

```
Frontend:    Streamlit 1.31+       Interface web moderne
Détection:   OpenCV 4.9+           Template Matching
Automation:  PyAutoGUI 0.9.54      Contrôle souris/clavier
Processing:  NumPy 1.26+           Traitement d'images
Images:      Pillow 10.2+          Gestion d'images
```

---

## 🐛 Support et résolution de problèmes

---

## ⚠️ Informations importantes

### 🔒 Avertissement légal

```
⚠️ L'utilisation d'auto-clickers peut être contraire aux conditions 
d'utilisation d'Albion Online. Ce logiciel est fourni à des fins 
éducatives uniquement.

UTILISEZ À VOS PROPRES RISQUES.
```

### 📊 Performance

| Métrique | Valeur |
|----------|--------|
| Temps par cycle | 600-800ms (détection) / 400-500ms (coordonnées) |
| Précision | ~95% (confidence 0.7) |
| CPU moyen | 5-10% |
| RAM moyenne | ~150 MB |

### ✅ Compatibilité

- ✅ **Windows 10/11**: Testé et fonctionnel
- ⚠️ **Linux**: Non testé (devrait fonctionner)
- ⚠️ **macOS**: Permissions accessibilité requises

---

## 🐛 Support et résolution de problèmes

### Questions fréquentes

| Problème | Solution |
|----------|----------|
| "Template non trouvé" | Recalibrer le bouton |
| "Échec du clic sur X" | Baisser la confiance (0.6 au lieu de 0.7) |
| Clique au mauvais endroit | Recalibrer tous les boutons |
| Interface ne se lance pas | `pip install -r requirements.txt --upgrade` |

### Diagnostic automatisé

```bash
python test_installation.py
```

---

## 📝 Licence

[MIT License](LICENSE) - Usage personnel. Utilisez de manière responsable.

---

## 🎉 Crédits

Créé avec ❤️ pour la communauté Albion Online

**Version**: 2.0.0  
**Date**: Février 2026  
**Status**: Stable

---

<div align="center">

**[⬆ Retour en haut](#-auto-sell-albion-online-v20)**

Made with Streamlit, OpenCV, and Python 🐍

</div>
