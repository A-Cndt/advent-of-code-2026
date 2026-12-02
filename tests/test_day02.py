"""Tests unitaires de la solution du jour 02 de l'Advent of Code 2026.

Lancement depuis la racine du projet ::

    pytest tests/test_day02.py -v
"""

# =============================================================================
# 1. IMPORTS
# =============================================================================
from __future__ import annotations

import importlib.util
from itertools import permutations
from pathlib import Path
from types import ModuleType

import pytest

# =============================================================================
# 2. CONFIGURATION
# =============================================================================
ROOT_DIR = Path(__file__).resolve().parent.parent
SOLUTION_PATH = ROOT_DIR / "days" / "day02" / "solution.py"

# Rappel : la piste est la séquence cyclique "roygbv". Le robot démarre sur
# la position 0 (un « r ») et rejoint à chaque instruction la prochaine
# occurrence STRICTEMENT suivante de la couleur demandée.
# Exemple : "r" -> 6 (et non 0), car la position courante est exclue.


# =============================================================================
# 3. FONCTIONS UTILITAIRES
# =============================================================================
def load_solution() -> ModuleType:
    """Charge le module ``solution.py`` à partir de son chemin.

    :return: module de solution chargé
    :raises ImportError: si le module ne peut pas être chargé
    """
    spec = importlib.util.spec_from_file_location(
        "aoc_day02_solution",
        SOLUTION_PATH,
    )

    if spec is None or spec.loader is None:
        raise ImportError(f"Impossible de charger : {SOLUTION_PATH}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module


# =============================================================================
# 4. FIXTURES
# =============================================================================
@pytest.fixture(scope="module")
def solution() -> ModuleType:
    """Fournit le module de solution, chargé une seule fois.

    :return: module ``solution.py``
    """
    return load_solution()


# =============================================================================
# 5. TESTS DE parse()
# =============================================================================
class TestParse:
    """Tests de la fonction ``parse``."""

    def test_returns_program(self, solution: ModuleType) -> None:
        """Le programme est retourné tel quel s'il est propre."""
        assert solution.parse("roygbv") == "roygbv"

    def test_strips_whitespace(self, solution: ModuleType) -> None:
        """Les espaces et retours à la ligne en bordure sont supprimés."""
        assert solution.parse("  roy\n") == "roy"

    @pytest.mark.parametrize("data", ["", "\n", "  \n\n "])
    def test_empty_input(self, solution: ModuleType, data: str) -> None:
        """Une entrée vide ou blanche donne une chaîne vide."""
        assert solution.parse(data) == ""


# =============================================================================
# 6. TESTS DE calculate_distance()
# =============================================================================
class TestCalculateDistance:
    """Tests de la fonction ``calculate_distance``."""

    @pytest.mark.parametrize(
        ("program", "expected"),
        [
            # Première occurrence de chaque couleur depuis la position 0
            ("o", 1),
            ("g", 3),
            # « r » : la position 0 est exclue, il faut faire un tour (6)
            ("r", 6),
            # Couleurs successives dans l'ordre de la piste
            ("ro", 7),
            ("oy", 2),
            ("roygbv", 11),
            # Passage obligé par un nouveau tour de piste
            ("yo", 7),
            ("vr", 6),
            ("vrv", 11),
            ("ov", 5),
            # Même couleur répétée : un tour complet (6) à chaque fois
            ("rr", 12),
            ("ggg", 15),
            ("bbb", 16),
        ],
    )
    def test_known_values(
        self,
        solution: ModuleType,
        program: str,
        expected: int,
    ) -> None:
        """Vérifie la distance sur des programmes calculés à la main.

        :param solution: module de solution
        :param program: suite d'instructions de couleurs
        :param expected: distance attendue
        """
        assert solution.calculate_distance(program) == expected

    def test_returns_int(self, solution: ModuleType) -> None:
        """Le résultat est bien un entier."""
        assert isinstance(solution.calculate_distance("roy"), int)

    def test_distance_is_positive_per_instruction(
        self,
        solution: ModuleType,
    ) -> None:
        """Chaque instruction coûte entre 1 et 6 unités de distance."""
        program = "vgrobyyrr"
        distance = solution.calculate_distance(program)

        assert len(program) <= distance <= 6 * len(program)

    def test_unknown_color_raises(self, solution: ModuleType) -> None:
        """Une couleur absente de la piste lève une ``ValueError``."""
        with pytest.raises(ValueError):
            solution.calculate_distance("x")

    def test_uppercase_color_raises(self, solution: ModuleType) -> None:
        """La casse compte : « R » n'est pas une couleur valide."""
        with pytest.raises(ValueError):
            solution.calculate_distance("R")


# =============================================================================
# 7. TESTS DE part1()
# =============================================================================
class TestPart1:
    """Tests de la fonction ``part1``."""

    def test_example(self, solution: ModuleType) -> None:
        """Le tour complet des six couleurs coûte 11."""
        assert solution.part1("roygbv") == 11

    def test_ignores_surrounding_whitespace(
        self,
        solution: ModuleType,
    ) -> None:
        """Les espaces et retours à la ligne en bordure sont ignorés."""
        # r -> 6, o -> 7, y -> 8
        assert solution.part1("  roy\n") == 8

    def test_empty_input_returns_zero(self, solution: ModuleType) -> None:
        """Sans instruction, la distance parcourue est nulle."""
        assert solution.part1("") == 0

    def test_order_matters(self, solution: ModuleType) -> None:
        """L'ordre des instructions change la distance en partie 1."""
        assert solution.part1("oy") == 2
        assert solution.part1("yo") == 7

    def test_matches_calculate_distance(
        self,
        solution: ModuleType,
    ) -> None:
        """La partie 1 est la distance du programme non modifié."""
        program = "gbvroyyg"

        assert solution.part1(program) == solution.calculate_distance(
            program,
        )

    def test_large_input(self, solution: ModuleType) -> None:
        """Un long programme est traité correctement."""
        # 1000 fois « r » : un tour complet à chaque instruction.
        assert solution.part1("r" * 1000) == 6000

    def test_unknown_color_raises(self, solution: ModuleType) -> None:
        """Une couleur inconnue lève une ``ValueError``."""
        with pytest.raises(ValueError):
            solution.part1("rox")


# =============================================================================
# 8. TESTS DE part2()
# =============================================================================
class TestPart2:
    """Tests de la fonction ``part2``."""

    @pytest.mark.parametrize(
        ("data", "expected"),
        [
            # Une seule instruction : réordonner ne change rien
            ("r", 6),
            ("o", 1),
            # Même couleur répétée
            ("rr", 12),
            ("ggg", 15),
            # Programme réordonné en « ro » (r avant o)
            ("or", 7),
            # Programme réordonné en « yo »
            ("oy", 7),
            # Programme réordonné en « rvbgyo » : 6 + 5 * 5
            ("roygbv", 31),
            # Programme réordonné en « rvv » : 6 + 5 + 6
            ("vrv", 17),
        ],
    )
    def test_known_values(
        self,
        solution: ModuleType,
        data: str,
        expected: int,
    ) -> None:
        """Vérifie la partie 2 sur des cas calculés à la main.

        :param solution: module de solution
        :param data: programme brut
        :param expected: distance attendue après réordonnancement
        """
        assert solution.part2(data) == expected

    def test_ignores_surrounding_whitespace(
        self,
        solution: ModuleType,
    ) -> None:
        """Les espaces et retours à la ligne en bordure sont ignorés."""
        assert solution.part2("  roygbv\n") == 31

    def test_order_independent(self, solution: ModuleType) -> None:
        """Seules les fréquences comptent : l'ordre d'entrée est sans effet."""
        reference = solution.part2("roygbv")

        assert solution.part2("vbgyor") == reference
        assert solution.part2("gvrbyo") == reference

    def test_never_lower_than_part1(self, solution: ModuleType) -> None:
        """Le réordonnancement ne peut pas diminuer la distance."""
        for program in ("roygbv", "oy", "vrv", "bgybgy", "yo"):
            assert solution.part2(program) >= solution.part1(program)

    def test_large_input(self, solution: ModuleType) -> None:
        """Un long programme est traité correctement."""
        assert solution.part2("r" * 1000) == 6000

    @pytest.mark.parametrize("program", ["royg", "rbbgo", "vvoy", "gyb"])
    def test_is_maximum_over_all_permutations(
        self,
        solution: ModuleType,
        program: str,
    ) -> None:
        """La partie 2 donne la distance maximale de tous les ordres possibles.

        Test par force brute : on essaie chaque permutation du programme
        et on vérifie qu'aucune ne dépasse le résultat de ``part2``.

        :param solution: module de solution
        :param program: petit programme dont on teste toutes les permutations
        """
        best = max(
            solution.calculate_distance("".join(order))
            for order in set(permutations(program))
        )

        assert solution.part2(program) == best

    def test_unknown_color_is_ignored(self, solution: ModuleType) -> None:
        """Une couleur inconnue est ignorée silencieusement en partie 2.

        Test de caractérisation : contrairement à la partie 1, le
        réordonnancement ne parcourt que ``COLOR_PATTERN``, donc les
        caractères inconnus disparaissent du programme reconstruit.
        """
        assert solution.part2("x") == 0
        assert solution.part2("rx") == 6

    def test_empty_input_raises(self, solution: ModuleType) -> None:
        """Une entrée vide lève une ``ValueError`` en partie 2.

        Test de caractérisation : la piste construite à partir d'un
        programme vide ne contient qu'un seul « r », donc la recherche
        de la prochaine occurrence échoue.
        """
        with pytest.raises(ValueError):
            solution.part2("")
