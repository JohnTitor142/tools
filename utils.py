"""
Module d'utilitaires pour l'auto-vente Albion Online
Contient les classes et fonctions helper
"""

import json
import time
import pyautogui as pg
import cv2
import numpy as np
from pathlib import Path
from typing import Optional, Tuple, Dict
from dataclasses import dataclass
import logging

# Configuration du logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ButtonConfig:
    """Configuration d'un bouton"""
    name: str
    coords: Optional[Tuple[int, int]] = None
    template_width: int = 100
    template_height: int = 40
    confidence: float = 0.7
    description: str = ""


class CoordinatesManager:
    """Gère le chargement et la sauvegarde des coordonnées"""
    
    def __init__(self, coords_file: Path):
        self.coords_file = coords_file
    
    def load(self) -> Dict[str, Optional[Tuple[int, int]]]:
        """Charge les coordonnées depuis le fichier JSON"""
        if not self.coords_file.exists():
            logger.warning(f"Fichier {self.coords_file} introuvable")
            return {}
        
        try:
            with open(self.coords_file, 'r') as f:
                data = json.load(f)
                # Convertir les listes en tuples
                return {k: tuple(v) if v else None for k, v in data.items()}
        except Exception as e:
            logger.error(f"Erreur lors du chargement des coordonnées: {e}")
            return {}
    
    def save(self, coords: Dict[str, Optional[Tuple[int, int]]]):
        """Sauvegarde les coordonnées dans le fichier JSON"""
        try:
            # Convertir les tuples en listes pour JSON
            data = {k: list(v) if v else None for k, v in coords.items()}
            with open(self.coords_file, 'w') as f:
                json.dump(data, f, indent=2)
            logger.info(f"Coordonnées sauvegardées dans {self.coords_file}")
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde: {e}")


class TemplateManager:
    """Gère les templates de boutons"""
    
    def __init__(self, templates_dir: Path):
        self.templates_dir = templates_dir
        self.templates_dir.mkdir(exist_ok=True)
    
    def save_template(self, name: str, x: int, y: int, width: int = 100, height: int = 40) -> Optional[Path]:
        """Capture et sauvegarde un template de bouton"""
        try:
            # Capturer une région autour des coordonnées
            region = (x - width//2, y - height//2, width, height)
            screenshot = pg.screenshot(region=region)
            
            # Convertir en array numpy et sauvegarder
            img_array = np.array(screenshot)
            template_path = self.templates_dir / f"{name}.png"
            cv2.imwrite(str(template_path), cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR))
            
            logger.info(f"Template '{name}' sauvegardé: {template_path}")
            return template_path
        except Exception as e:
            logger.error(f"Erreur lors de la sauvegarde du template '{name}': {e}")
            return None
    
    def get_template_path(self, name: str) -> Optional[Path]:
        """Retourne le chemin d'un template s'il existe"""
        template_path = self.templates_dir / f"{name}.png"
        return template_path if template_path.exists() else None
    
    def delete_template(self, name: str) -> bool:
        """Supprime un template"""
        template_path = self.templates_dir / f"{name}.png"
        if template_path.exists():
            template_path.unlink()
            logger.info(f"Template '{name}' supprimé")
            return True
        return False
    
    def list_templates(self):
        """Liste tous les templates disponibles"""
        return list(self.templates_dir.glob("*.png"))


class ButtonDetector:
    """Détecte les boutons à l'écran en utilisant template matching"""
    
    @staticmethod
    def capture_screen(region: Optional[Tuple[int, int, int, int]] = None) -> np.ndarray:
        """
        Capture l'écran ou une région spécifique
        
        Args:
            region: (x, y, width, height) ou None pour tout l'écran
        
        Returns:
            Image au format BGR (OpenCV)
        """
        screenshot = pg.screenshot(region=region)
        return cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
    
    @staticmethod
    def find_button(
        template: np.ndarray,
        screen: Optional[np.ndarray] = None,
        confidence: float = 0.7,
        search_region: Optional[Tuple[int, int, int, int]] = None
    ) -> Optional[Tuple[int, int, float]]:
        """
        Trouve un bouton à l'écran en utilisant template matching
        
        Args:
            template: Image du template (format BGR)
            screen: Image de l'écran (si None, capture automatique)
            confidence: Seuil de confiance (0-1)
            search_region: Région de recherche (x, y, width, height)
        
        Returns:
            (x, y, match_value) coordonnées du centre du bouton et score, ou None
        """
        if screen is None:
            screen = ButtonDetector.capture_screen(search_region)
        
        if template is None or screen is None:
            return None
        
        try:
            # Template matching
            result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            
            if max_val >= confidence:
                # Calculer le centre du bouton
                h, w = template.shape[:2]
                center_x = max_loc[0] + w // 2
                center_y = max_loc[1] + h // 2
                
                # Ajuster si une région de recherche a été spécifiée
                if search_region:
                    center_x += search_region[0]
                    center_y += search_region[1]
                
                logger.debug(f"Bouton détecté à ({center_x}, {center_y}) avec confiance {max_val:.2f}")
                return (center_x, center_y, max_val)
            else:
                logger.debug(f"Bouton non détecté (confiance max: {max_val:.2f})")
        except Exception as e:
            logger.error(f"Erreur lors de la détection: {e}")
        
        return None
    
    @staticmethod
    def find_button_from_file(
        template_path: Path,
        confidence: float = 0.7,
        search_region: Optional[Tuple[int, int, int, int]] = None
    ) -> Optional[Tuple[int, int, float]]:
        """
        Trouve un bouton en chargeant le template depuis un fichier
        
        Args:
            template_path: Chemin vers l'image du template
            confidence: Seuil de confiance
            search_region: Région de recherche
        
        Returns:
            (x, y, match_value) ou None
        """
        if not template_path.exists():
            logger.warning(f"Template introuvable: {template_path}")
            return None
        
        template = cv2.imread(str(template_path))
        return ButtonDetector.find_button(template, confidence=confidence, search_region=search_region)
    
    @staticmethod
    def visualize_detection(
        template: np.ndarray,
        screen: Optional[np.ndarray] = None,
        confidence: float = 0.7
    ) -> np.ndarray:
        """
        Visualise la détection pour le débogage
        
        Returns:
            Image RGB avec rectangle de détection
        """
        if screen is None:
            screen = ButtonDetector.capture_screen()
        
        result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        
        # Créer une copie pour dessiner
        debug_img = screen.copy()
        
        if max_val >= confidence:
            h, w = template.shape[:2]
            # Rectangle vert pour détection réussie
            cv2.rectangle(debug_img, max_loc, (max_loc[0] + w, max_loc[1] + h), (0, 255, 0), 3)
            cv2.putText(
                debug_img,
                f"Match: {max_val:.2f}",
                (max_loc[0], max_loc[1] - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )
        else:
            # Rectangle rouge pour échec
            h, w = template.shape[:2]
            cv2.rectangle(debug_img, max_loc, (max_loc[0] + w, max_loc[1] + h), (0, 0, 255), 3)
            cv2.putText(
                debug_img,
                f"No match: {max_val:.2f}",
                (max_loc[0], max_loc[1] - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )
        
        return cv2.cvtColor(debug_img, cv2.COLOR_BGR2RGB)


class AutoClicker:
    """Gère les actions de clic automatiques"""
    
    def __init__(
        self,
        coords_manager: CoordinatesManager,
        template_manager: TemplateManager,
        use_detection: bool = True,
        default_confidence: float = 0.7
    ):
        self.coords_manager = coords_manager
        self.template_manager = template_manager
        self.use_detection = use_detection
        self.default_confidence = default_confidence
        self.coords = coords_manager.load()
    
    def click_button(
        self,
        button_name: str,
        confidence: Optional[float] = None,
        duration: float = 0.1
    ) -> bool:
        """
        Clique sur un bouton en essayant d'abord la détection visuelle
        
        Args:
            button_name: Nom du bouton
            confidence: Seuil de confiance (utilise default_confidence si None)
            duration: Durée du mouvement de souris
        
        Returns:
            True si le clic a réussi, False sinon
        """
        confidence = confidence or self.default_confidence
        coords = None
        
        # Essayer la détection visuelle si activée
        if self.use_detection:
            template_path = self.template_manager.get_template_path(button_name)
            if template_path:
                result = ButtonDetector.find_button_from_file(template_path, confidence)
                if result:
                    coords = (result[0], result[1])
                    logger.info(f"Bouton '{button_name}' détecté visuellement (confiance: {result[2]:.2f})")
        
        # Utiliser les coordonnées de fallback si nécessaire
        if coords is None:
            coords = self.coords.get(button_name)
            if coords:
                logger.info(f"Utilisation des coordonnées de fallback pour '{button_name}'")
            else:
                logger.error(f"Aucune coordonnée disponible pour '{button_name}'")
                return False
        
        # Effectuer le clic
        try:
            pg.moveTo(coords[0], coords[1], duration=duration)
            pg.click()
            logger.info(f"Clic effectué sur '{button_name}' à {coords}")
            return True
        except Exception as e:
            logger.error(f"Erreur lors du clic sur '{button_name}': {e}")
            return False
    
    def execute_sequence(
        self,
        sequence: list[str],
        delay: float = 0.2,
        confidence: Optional[float] = None
    ) -> bool:
        """
        Exécute une séquence de clics
        
        Args:
            sequence: Liste des noms de boutons à cliquer dans l'ordre
            delay: Délai entre chaque clic (secondes)
            confidence: Seuil de confiance
        
        Returns:
            True si toute la séquence a réussi, False sinon
        """
        for button_name in sequence:
            if not self.click_button(button_name, confidence):
                logger.error(f"Échec de la séquence à l'étape '{button_name}'")
                return False
            time.sleep(delay)
        
        logger.info("Séquence terminée avec succès")
        return True


def countdown(seconds: int, message: str = "Début dans"):
    """Affiche un compte à rebours"""
    for i in range(seconds, 0, -1):
        print(f"\r{message} {i} secondes...", end="", flush=True)
        time.sleep(1)
    print("\r" + " " * 50 + "\r", end="", flush=True)
