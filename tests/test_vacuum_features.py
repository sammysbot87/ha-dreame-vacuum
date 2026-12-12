"""Check vacuum feature flags against Home Assistant 2026.12's public API."""

import ast
from pathlib import Path
import unittest


# From homeassistant/components/vacuum/const.py in Home Assistant 2026.12.2.
SUPPORTED_FEATURES = {
    "TURN_ON", "TURN_OFF", "PAUSE", "STOP", "RETURN_HOME", "FAN_SPEED",
    "STATUS", "SEND_COMMAND", "LOCATE", "CLEAN_SPOT", "MAP", "STATE",
    "START", "CLEAN_AREA",
}


class VacuumFeatureCompatibilityTest(unittest.TestCase):
    def test_feature_expression_uses_supported_members(self):
        source = Path(__file__).resolve().parents[1] / "custom_components/dreame_cloud/vacuum.py"
        module = ast.parse(source.read_text())
        vacuum_class = next(
            node for node in module.body
            if isinstance(node, ast.ClassDef) and node.name == "DreameVacuumEntity"
        )
        feature_assignment = next(
            node for node in vacuum_class.body
            if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "_attr_supported_features"
                    for target in node.targets)
        )
        used = {
            node.attr for node in ast.walk(feature_assignment.value)
            if isinstance(node, ast.Attribute)
            and isinstance(node.value, ast.Name)
            and node.value.id == "VacuumEntityFeature"
        }
        self.assertLessEqual(used, SUPPORTED_FEATURES)
        self.assertIn("START", used)
        self.assertIn("STATE", used)
        self.assertNotIn("STATUS", used)  # Deprecated for StateVacuumEntity.


if __name__ == "__main__":
    unittest.main()
