import pytest

from agents.registry import (
    AlgorithmUnavailableError,
    OFFICIAL_ALGORITHMS,
    UnknownAlgorithmError,
    algorithms_for_level,
    get_algorithm,
    official_algorithm_names,
)


def test_registry_contains_six_groups_of_three_algorithms():
    assert len(OFFICIAL_ALGORITHMS) == 18
    assert len(set(official_algorithm_names())) == 18
    for level in range(1, 7):
        assert len(algorithms_for_level(level)) == 3


def test_current_availability_is_explicit():
    available = [spec for spec in OFFICIAL_ALGORITHMS if spec.available]
    unavailable = [spec for spec in OFFICIAL_ALGORITHMS if not spec.available]
    assert len(available) == 18
    assert len(unavailable) == 0


def test_aliases_resolve_to_canonical_specs():
    assert get_algorithm('Greedy').name == 'Greedy Best-First'
    assert get_algorithm('Backtracking CSP').name == 'Backtracking'
    assert get_algorithm('ac3').name == 'AC-3'


def test_unknown_and_unavailable_algorithms_have_distinct_errors():
    with pytest.raises(UnknownAlgorithmError):
        get_algorithm('not-an-algorithm')
    
    from agents.registry import AlgorithmSpec
    dummy_spec = AlgorithmSpec('Dummy', 'DummyGroup', 1, None)
    with pytest.raises(AlgorithmUnavailableError, match='chưa được cài đặt'):
        dummy_spec.create_agent()
