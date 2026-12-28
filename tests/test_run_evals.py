import pytest
from run_evals import report_files, seeds_for


def test_each_repetition_has_its_own_seed() -> None:
    assert seeds_for(repeats=3, temperature=0.7) == [0, 1, 2]


def test_at_temperature_0_there_is_one_run_without_a_seed() -> None:
    assert seeds_for(repeats=1, temperature=0) == [None]


def test_repeating_at_temperature_0_is_an_error() -> None:
    with pytest.raises(ValueError, match="same answer"):
        seeds_for(repeats=3, temperature=0)


def test_zero_repetitions_is_an_error() -> None:
    with pytest.raises(ValueError, match="1 or more"):
        seeds_for(repeats=0, temperature=0.7)


def test_a_dot_in_the_label_stays_in_the_file_names() -> None:
    files = report_files("2026-12-28-model-qwen3.5-9b")
    assert [file.name for file in files] == ["2026-12-28-model-qwen3.5-9b.json", "2026-12-28-model-qwen3.5-9b.md"]
