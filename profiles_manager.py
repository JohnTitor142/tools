"""
Gestionnaire de profils pour sauvegarder et charger différentes configurations
"""

import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional


class ProfileManager:
    """Gère les profils de configuration (coordonnées + templates)"""
    
    def __init__(self, profiles_dir: Path = Path("profiles")):
        self.profiles_dir = profiles_dir
        self.profiles_dir.mkdir(exist_ok=True)
        self.coords_file = Path("coordinates.json")
        self.templates_dir = Path("button_templates")
    
    def save_profile(self, profile_name: str) -> bool:
        """
        Sauvegarde le profil actuel
        
        Args:
            profile_name: Nom du profil
        
        Returns:
            True si succès, False sinon
        """
        try:
            profile_dir = self.profiles_dir / profile_name
            profile_dir.mkdir(exist_ok=True)
            
            # Sauvegarder les coordonnées
            if self.coords_file.exists():
                shutil.copy2(self.coords_file, profile_dir / "coordinates.json")
            
            # Sauvegarder les templates
            if self.templates_dir.exists():
                templates_dest = profile_dir / "button_templates"
                if templates_dest.exists():
                    shutil.rmtree(templates_dest)
                shutil.copytree(self.templates_dir, templates_dest)
            
            # Sauvegarder les métadonnées
            metadata = {
                "name": profile_name,
                "created_at": datetime.now().isoformat(),
                "description": f"Profil {profile_name}"
            }
            
            with open(profile_dir / "metadata.json", 'w') as f:
                json.dump(metadata, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Erreur lors de la sauvegarde du profil: {e}")
            return False
    
    def load_profile(self, profile_name: str) -> bool:
        """
        Charge un profil existant
        
        Args:
            profile_name: Nom du profil
        
        Returns:
            True si succès, False sinon
        """
        try:
            profile_dir = self.profiles_dir / profile_name
            
            if not profile_dir.exists():
                print(f"Profil '{profile_name}' introuvable")
                return False
            
            # Charger les coordonnées
            coords_source = profile_dir / "coordinates.json"
            if coords_source.exists():
                shutil.copy2(coords_source, self.coords_file)
            
            # Charger les templates
            templates_source = profile_dir / "button_templates"
            if templates_source.exists():
                if self.templates_dir.exists():
                    shutil.rmtree(self.templates_dir)
                shutil.copytree(templates_source, self.templates_dir)
            
            return True
        except Exception as e:
            print(f"Erreur lors du chargement du profil: {e}")
            return False
    
    def list_profiles(self) -> List[Dict[str, str]]:
        """
        Liste tous les profils disponibles
        
        Returns:
            Liste de dictionnaires avec les informations des profils
        """
        profiles = []
        
        for profile_dir in self.profiles_dir.iterdir():
            if profile_dir.is_dir():
                metadata_file = profile_dir / "metadata.json"
                
                if metadata_file.exists():
                    try:
                        with open(metadata_file, 'r') as f:
                            metadata = json.load(f)
                        profiles.append(metadata)
                    except Exception:
                        # Profil sans métadonnées valides
                        profiles.append({
                            "name": profile_dir.name,
                            "created_at": "Unknown",
                            "description": profile_dir.name
                        })
                else:
                    profiles.append({
                        "name": profile_dir.name,
                        "created_at": "Unknown",
                        "description": profile_dir.name
                    })
        
        return sorted(profiles, key=lambda x: x.get("created_at", ""), reverse=True)
    
    def delete_profile(self, profile_name: str) -> bool:
        """
        Supprime un profil
        
        Args:
            profile_name: Nom du profil
        
        Returns:
            True si succès, False sinon
        """
        try:
            profile_dir = self.profiles_dir / profile_name
            
            if profile_dir.exists():
                shutil.rmtree(profile_dir)
                return True
            
            return False
        except Exception as e:
            print(f"Erreur lors de la suppression du profil: {e}")
            return False
    
    def export_profile(self, profile_name: str, export_path: Path) -> bool:
        """
        Exporte un profil vers un fichier ZIP
        
        Args:
            profile_name: Nom du profil
            export_path: Chemin du fichier ZIP de destination
        
        Returns:
            True si succès, False sinon
        """
        try:
            import zipfile
            
            profile_dir = self.profiles_dir / profile_name
            
            if not profile_dir.exists():
                return False
            
            with zipfile.ZipFile(export_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file in profile_dir.rglob('*'):
                    if file.is_file():
                        arcname = file.relative_to(profile_dir)
                        zipf.write(file, arcname)
            
            return True
        except Exception as e:
            print(f"Erreur lors de l'export du profil: {e}")
            return False
    
    def import_profile(self, zip_path: Path, profile_name: str) -> bool:
        """
        Importe un profil depuis un fichier ZIP
        
        Args:
            zip_path: Chemin du fichier ZIP
            profile_name: Nom pour le profil importé
        
        Returns:
            True si succès, False sinon
        """
        try:
            import zipfile
            
            profile_dir = self.profiles_dir / profile_name
            profile_dir.mkdir(exist_ok=True)
            
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                zipf.extractall(profile_dir)
            
            return True
        except Exception as e:
            print(f"Erreur lors de l'import du profil: {e}")
            return False


def create_default_profiles():
    """Crée des profils par défaut pour différentes résolutions"""
    manager = ProfileManager()
    
    # Les profils par défaut peuvent être créés ici
    # mais nécessitent une calibration manuelle
    
    print("Profils par défaut créés (calibration requise)")


if __name__ == "__main__":
    # Test du gestionnaire de profils
    manager = ProfileManager()
    
    print("Profils disponibles:")
    for profile in manager.list_profiles():
        print(f"  - {profile['name']} (créé le {profile['created_at']})")
