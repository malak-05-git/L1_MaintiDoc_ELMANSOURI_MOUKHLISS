"""
MAINTiDOC - Gestionnaire et chargeur de prompts versionnes en YAML.
Assure la tracabilite des versions de prompts conformement a la Section 7 du CdC.
"""

import os
from typing import Dict, Any, Optional
import yaml


PROMPTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "prompts")


class PromptLoader:
    """Chargeur de prompts avec mise en cache et validation de schema."""

    def __init__(self, prompts_directory: Optional[str] = None):
        self.prompts_dir = prompts_directory or PROMPTS_DIR
        self._cache: Dict[str, Dict[str, Any]] = {}

    def load_prompt(self, prompt_filename: str) -> Dict[str, Any]:
        """Charge un fichier YAML de prompt et valide sa structure."""
        if prompt_filename in self._cache:
            return self._cache[prompt_filename]

        filepath = os.path.join(self.prompts_dir, prompt_filename)
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Fichier de prompt introuvable : {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        required_keys = ["name", "version", "system_prompt", "user_template"]
        missing = [k for k in required_keys if k not in data]
        if missing:
            raise ValueError(f"Le prompt '{prompt_filename}' est incomplet. Cles manquantes : {missing}")

        self._cache[prompt_filename] = data
        return data

    def format_prompt(self, prompt_filename: str, **kwargs) -> Dict[str, str]:
        """Charge le prompt et substitue les variables dans le template utilisateur."""
        prompt_data = self.load_prompt(prompt_filename)
        system_prompt = prompt_data["system_prompt"]
        user_template = prompt_data["user_template"]

        try:
            formatted_user = user_template.format(**kwargs)
        except KeyError as e:
            raise KeyError(f"Variable manquante pour formater le prompt '{prompt_filename}' : {e}")

        return {
            "name": prompt_data["name"],
            "version": prompt_data["version"],
            "system_prompt": system_prompt,
            "user_prompt": formatted_user
        }
