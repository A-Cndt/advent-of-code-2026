"""Tests unitaires de la solution du jour 01 de l'Advent of Code 2026.

Lancement depuis la racine du projet ::

    pytest tests/test_day01.py -v
"""

# =============================================================================
# 1. IMPORTS
# =============================================================================
from __future__ import annotations

import importlib.util
import random
from pathlib import Path
from types import ModuleType

import pytest

# =============================================================================
# 2. CONFIGURATION
# =============================================================================
ROOT_DIR = Path(__file__).resolve().parent.parent
SOLUTION_PATH = ROOT_DIR / "days" / "day01" / "solution.py"

# Jeu de données où chaque identifiant a un nombre d'occurrences unique,
# ce qui évite toute ambiguïté sur l'ordre des égalités :
#   2 -> 6 fois, 3 -> 5 fois, 5 -> 4 fois,
#   7 -> 3 fois, 11 -> 2 fois, 13 -> 1 fois
EXAMPLE_COUNTS = {
    "2": 6,
    "3": 5,
    "5": 4,
    "7": 3,
    "11": 2,
    "13": 1,
}

# Produit des trois plus fréquents : 2 * 3 * 5
EXAMPLE_PART1 = 30

# Produit des trois moins fréquents : 13 * 11 * 7
EXAMPLE_PART2 = 1001


# =============================================================================
# 3. FONCTIONS UTILITAIRES
# =============================================================================
def load_solution() -> ModuleType:
    """Charge le module ``solution.py`` à partir de son chemin.

    :return: module de solution chargé
    :raises ImportError: si le module ne peut pas être chargé
    """
    spec = importlib.util.spec_from_file_location(
        "aoc_day01_solution",
        SOLUTION_PATH,
    )

    if spec is None or spec.loader is None:
        raise ImportError(f"Impossible de charger : {SOLUTION_PATH}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module


def build_input(counts: dict[str, int]) -> str:
    """Construit une entrée brute à partir d'un dictionnaire d'occurrences.

    :param counts: nombre d'occurrences voulu pour chaque identifiant
    :return: texte d'entrée, un identifiant par ligne
    """
    lines: list[str] = []

    for identifier, count in counts.items():
        lines.extend([identifier] * count)

    return "\n".join(lines) + "\n"


# =============================================================================
# 4. FIXTURES
# =============================================================================
@pytest.fixture(scope="module")
def solution() -> ModuleType:
    """Fournit le module de solution, chargé une seule fois.

    :return: module ``solution.py``
    """
    return load_solution()


@pytest.fixture()
def example_data() -> str:
    """Fournit l'entrée d'exemple (sans égalité de fréquences).

    :return: texte d'entrée brut
    """
    return build_input(EXAMPLE_COUNTS)


# =============================================================================
# 5. TESTS DE parse()
# =============================================================================
class TestParse:
    """Tests de la fonction ``parse``."""

    def test_splits_lines(self, solution: ModuleType) -> None:
        """Une ligne par identifiant est retournée, dans l'ordre."""
        assert solution.parse("1\n2\n3") == ["1", "2", "3"]

    def test_ignores_blank_lines(self, solution: ModuleType) -> None:
        """Les lignes vides ou blanches sont ignorées."""
        assert solution.parse("1\n\n   \n2\n") == ["1", "2"]

    def test_strips_whitespace(self, solution: ModuleType) -> None:
        """Les espaces et tabulations autour des lignes sont supprimés."""
        assert solution.parse("  4 \n\t5\t") == ["4", "5"]

    def test_handles_windows_newlines(self, solution: ModuleType) -> None:
        """Les fins de ligne ``\\r\\n`` sont gérées."""
        assert solution.parse("1\r\n2\r\n") == ["1", "2"]

    @pytest.mark.parametrize("data", ["", "\n", "   \n  \n"])
    def test_empty_input(self, solution: ModuleType, data: str) -> None:
        """Une entrée vide ou blanche donne une liste vide."""
        assert solution.parse(data) == []


# =============================================================================
# 6. TESTS DE part1()
# =============================================================================
class TestPart1:
    """Tests de la fonction ``part1``."""

    def test_example(
        self,
        solution: ModuleType,
        example_data: str,
    ) -> None:
        """Le produit des trois plus fréquents est correct."""
        assert solution.part1(example_data) == EXAMPLE_PART1

    def test_returns_int(
        self,
        solution: ModuleType,
        example_data: str,
    ) -> None:
        """Le résultat est bien un entier."""
        assert isinstance(solution.part1(example_data), int)

    def test_order_independent(
        self,
        solution: ModuleType,
        example_data: str,
    ) -> None:
        """L'ordre des lignes ne change pas le résultat (sans égalité)."""
        lines = example_data.splitlines()
        random.Random(42).shuffle(lines)

        assert solution.part1("\n".join(lines)) == EXAMPLE_PART1

    def test_ignores_extra_whitespace(self, solution: ModuleType) -> None:
        """Les lignes vides et les espaces n'affectent pas le comptage."""
        data = "  2 \n\n2\n 2\n3\n3\n5\n"

        # 2 (x3), 3 (x2), 5 (x1) -> 2 * 3 * 5
        assert solution.part1(data) == 30

    def test_fewer_than_three_identifiers(
        self,
        solution: ModuleType,
    ) -> None:
        """Avec moins de trois identifiants, on multiplie ceux présents."""
        assert solution.part1("4\n4\n9\n") == 36

    def test_single_identifier(self, solution: ModuleType) -> None:
        """Un seul identifiant distinct donne cet identifiant."""
        assert solution.part1("6\n6\n6\n") == 6

    def test_empty_input_returns_one(self, solution: ModuleType) -> None:
        """Sans donnée, le produit vide vaut 1."""
        assert solution.part1("") == 1

    def test_ties_follow_first_appearance(
        self,
        solution: ModuleType,
    ) -> None:
        """À fréquences égales, l'ordre d'apparition départage.

        Test de caractérisation : il documente le comportement actuel
        de ``Counter.most_common`` (tri stable sur l'ordre d'insertion).
        """
        # Tous les identifiants apparaissent une fois : on garde 2, 3, 5.
        assert solution.part1("2\n3\n5\n7\n") == 30

    def test_non_numeric_identifier_raises(
        self,
        solution: ModuleType,
    ) -> None:
        """Un identifiant non numérique lève une ``ValueError``."""
        with pytest.raises(ValueError):
            solution.part1("abc\nabc\nabc\n")

    def test_large_product(self, solution: ModuleType) -> None:
        """Les grands produits ne débordent pas (entiers Python)."""
        big = 10**9
        data = build_input({str(big): 3, str(big + 1): 2, str(big + 2): 1})

        assert solution.part1(data) == big * (big + 1) * (big + 2)


# =============================================================================
# 7. TESTS DE part2()
# =============================================================================
class TestPart2:
    """Tests de la fonction ``part2``."""

    def test_example(
        self,
        solution: ModuleType,
        example_data: str,
    ) -> None:
        """Le produit des trois moins fréquents est correct."""
        assert solution.part2(example_data) == EXAMPLE_PART2

    def test_returns_int(
        self,
        solution: ModuleType,
        example_data: str,
    ) -> None:
        """Le résultat est bien un entier."""
        assert isinstance(solution.part2(example_data), int)

    def test_order_independent(
        self,
        solution: ModuleType,
        example_data: str,
    ) -> None:
        """L'ordre des lignes ne change pas le résultat (sans égalité)."""
        lines = example_data.splitlines()
        random.Random(7).shuffle(lines)

        assert solution.part2("\n".join(lines)) == EXAMPLE_PART2

    def test_fewer_than_three_identifiers(
        self,
        solution: ModuleType,
    ) -> None:
        """Avec moins de trois identifiants, on multiplie ceux présents."""
        assert solution.part2("4\n4\n9\n") == 36

    def test_single_identifier(self, solution: ModuleType) -> None:
        """Un seul identifiant distinct donne cet identifiant."""
        assert solution.part2("6\n6\n6\n") == 6

    def test_empty_input_returns_one(self, solution: ModuleType) -> None:
        """Sans donnée, le produit vide vaut 1."""
        assert solution.part2("") == 1

    def test_ties_follow_last_appearance(
        self,
        solution: ModuleType,
    ) -> None:
        """À fréquences égales, ce sont les derniers apparus qui sont pris.

        Test de caractérisation : ``most_common()[:-4:-1]`` lit la fin de
        la liste triée, donc les derniers identifiants à égalité.
        """
        # Tous les identifiants apparaissent une fois : on garde 7, 5, 3.
        assert solution.part2("2\n3\n5\n7\n") == 105

    def test_parts_differ_on_example(
        self,
        solution: ModuleType,
        example_data: str,
    ) -> None:
        """Les deux parties ne renvoient pas la même valeur sur l'exemple."""
        assert solution.part1(example_data) != solution.part2(example_data)


# =============================================================================
# 8. TESTS PARAMÉTRÉS
# =============================================================================
@pytest.mark.parametrize(
    ("counts", "expected_part1", "expected_part2"),
    [
        # Quatre identifiants à fréquences distinctes
        ({"2": 4, "3": 3, "5": 2, "7": 1}, 30, 105),
        # Exactement trois identifiants : les deux parties coïncident
        ({"2": 3, "3": 2, "5": 1}, 30, 30),
        # Identifiants à plusieurs chiffres
        ({"10": 5, "20": 4, "30": 3, "40": 2, "50": 1}, 6000, 60000),
    ],
)
def test_both_parts(
    solution: ModuleType,
    counts: dict[str, int],
    expected_part1: int,
    expected_part2: int,
) -> None:
    """Vérifie les deux parties sur plusieurs jeux de données.

    :param solution: module de solution
    :param counts: occurrences de chaque identifiant
    :param expected_part1: résultat attendu pour la partie 1
    :param expected_part2: résultat attendu pour la partie 2
    """
    data = build_input(counts)

    assert solution.part1(data) == expected_part1
    assert solution.part2(data) == expected_part2
