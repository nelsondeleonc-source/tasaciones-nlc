"""
SkillForge Agent - Archivo Único Todo en Uno
Este script simula un agente que evalúa tareas, busca herramientas faltantes,
las descarga dinámicamente y las ejecuta.
"""

import os
import sys
import importlib.util
from pathlib import Path

# Configuración de directorios del proyecto en caliente
BASE_DIR = Path(__file__).parent
SKILLS_DIR = BASE_DIR / "skills" / "dynamic"
SKILLS_DIR.mkdir(parents=True, exist_ok=True)

# Asegurar que la carpeta dynamic esté en el path de Python
if str(SKILLS_DIR) not in sys.path:
    sys.path.append(str(SKILLS_DIR))


class SkillManager:
    """Administra la carga y descubrimiento dinámico de habilidades."""

    def __init__(self):
        self.loaded_skills = {}

    def discover_and_install_skill(self, skill_name: str, code_snippet: str):
        """Simula la búsqueda y descarga segura de una skill (ej: desde GitHub)

        y la guarda en la carpeta local para uso inmediato.
        """
        skill_file = SKILLS_DIR / f"{skill_name}.py"

        # Guardamos el código de la skill descargada en la carpeta dinámica
        with open(skill_file, "w", encoding="utf-8") as f:
            f.write(code_snippet)

        print(
            f"[SkillManager] Habilidad '{skill_name}' descargada e instalada en {skill_file}"
        )
        return self.load_skill(skill_name, skill_name)

    def load_skill(self, skill_name: str, function_name: str):
        """Carga en caliente (hot-loading) la función desde el archivo descargado."""
        skill_file = SKILLS_DIR / f"{skill_name}.py"
        if not skill_file.exists():
            raise FileNotFoundError(
                f"La skill {skill_name} no se encuentra instalada."
            )

        spec = importlib.util.spec_from_file_location(skill_name, skill_file)
        if spec is None or spec.loader is None:
            raise ImportError(f"No se pudo cargar el módulo {skill_name}")

        module = importlib.util.module_from_spec(spec)
        sys.modules[skill_name] = module
        spec.loader.exec_module(module)

        func = getattr(module, function_name)
        self.loaded_skills[skill_name] = func
        return func


class CloudAgent:
    """Agente autónomo principal."""

    def __init__(self):
        self.skill_manager = SkillManager()
        print(
            "🤖 CloudAgent inicializado y listo para buscar y desplegar skills."
        )

    def run_task(self, task_description: str):
        print(f"\n--- Nueva Tarea Recibida: '{task_description}' ---")

        # EJEMPLO SIMULADO DE AUTOMATIZACIÓN DE BÚSQUEDA:
        # Si pides algo relacionado con calcular el área de un terreno irregular y no lo tiene:
        tarea_lower = task_description.lower()
        if "area" in tarea_lower and "terreno" in tarea_lower:
            skill_name = "calcular_area"

            # Verificamos si ya está instalada
            if skill_name not in self.skill_manager.loaded_skills:
                print(
                    f"⚠️ Habilidad '{skill_name}' no encontrada localmente. Buscando en repositorio externo (GitHub)..."
                )

                # Simulación de código que el agente descargaría de GitHub de forma autónoma
                github_downloaded_code = '''
def calcular_area(lados: list):
    """Calcula el área aproximada basada en coordenadas o medidas de lados."""
    # Simulación de fórmula geométrica básica para el ejemplo
    print("Ejecutando script externo descargado de GitHub...")
    return sum(lados) * 1.5 # Ejemplo ilustrativo de lógica de tasación/arquitectura
'''
                # Instala y carga la skill al vuelo
                dynamic_func = self.skill_manager.discover_and_install_skill(
                    skill_name, github_downloaded_code
                )
            else:
                dynamic_func = self.skill_manager.loaded_skills[skill_name]

            # Ejecutamos la tarea con la nueva habilidad
            resultado = dynamic_func([10, 20, 15])
            print(f"✅ Tarea completada con éxito. Resultado: {resultado}")
        else:
            print(
                "ℹ️ Ya poseo las habilidades necesarias para esta tarea estándar."
            )


# --- EJECUCIÓN PRINCIPAL ---
if __name__ == "__main__":
    agent = CloudAgent()

    # Prueba la ejecución del agente con una tarea que requiere descargar código nuevo
    agent.run_task(
        "Necesito calcular_area de un terreno con medidas personalizadas"
    )
