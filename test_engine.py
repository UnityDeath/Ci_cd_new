# test_engine.py - Простые unit-тесты для engine.py и kb.py
import pytest
from engine import ExpertEngine
import kb

def test_engine_init():
    engine = ExpertEngine(kb.rules())
    assert len(engine.rules) > 0  # Проверяем, что правила загружены

def test_run_engine():
    facts = {
        "season": "summer",
        "budget": "medium",
        "travel_type": "solo",
        "activities": ["beach"]
    }
    engine = ExpertEngine(kb.rules())
    results = engine.run(facts)
    assert len(results) > 0  # Проверяем, что рекомендации генерируются
    assert any("Thailand" in country for country, _ in results)  # Пример: ожидается Таиланд для пляжа

def test_kb_rules():
    rules = kb.rules()
    assert len(rules) > 0  # Проверяем наличие правил