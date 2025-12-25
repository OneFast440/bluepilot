from openpilot.selfdrive.ui.sunnypilot.layouts.settings.vehicle.brands.base import BrandSettings
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.sunnypilot.widgets.list_view import toggle_item_sp, multiple_button_item_sp


class FordSettings(BrandSettings):
  def __init__(self):
    super().__init__()

    # Boolean toggles (bound directly to Params via param=...)
    self.human_turn_reset_toggle = toggle_item_sp(
      tr("Human Turn Reset"),
      tr("If enabled, a human steering input will reset current automatic turn handling."),
      param="HumanTurnReset",
      callback=self._on_toggle_changed
    )

    self.advanced_lane_positioning_toggle = toggle_item_sp(
      tr("Enable Advanced Lane Positioning"),
      tr("Enable advanced lane positioning features (experimental)."),
      param="EnableAdvancedLanePositioning",
      callback=self._on_toggle_changed
    )

    self.lanefull_mode_toggle = toggle_item_sp(
      tr("Enable Lanefull Mode"),
      tr("Enable lanefull mode (full-width lane behaviors)."),
      param="EnableLanefullMode",
      callback=self._on_toggle_changed
    )

    # Predicted Curvature Blend Ratio (0.20 - 0.60 step 0.1)
    self._pc_values = [0.2, 0.3, 0.4, 0.5, 0.6]
    pc_labels = [f"{v:.2f}" for v in self._pc_values]
    self.predicted_curvature_item = multiple_button_item_sp(
      tr("Predicted Curvature Blend Ratio"),
      tr("Blend ratio applied to predicted curvature. Adjust reliance on predicted vs measured curvature."),
      pc_labels,
      button_width=160,
      callback=self._on_predicted_curvature_selected,
      param="PredictedCurvatureBlendRatio",
      inline=False
    )

    # Lane Change Factor (0.5 - 1.0 step 0.05)
    self._lc_values = [round(0.5 + i * 0.05, 2) for i in range(11)]  # 0.50 .. 1.00
    lc_labels = [f"{v:.2f}" for v in self._lc_values]
    self.lane_change_factor_item = multiple_button_item_sp(
      tr("Lane Change Factor"),
      tr("Multiplier used during automated lane changes. Higher values increase aggressiveness."),
      lc_labels,
      button_width=80,
      callback=self._on_lane_change_factor_selected,
      param="LaneChangeFactor",
      inline=False
    )

    # Order shown in Ford brand settings
    self.items = [
      self.human_turn_reset_toggle,
      self.predicted_curvature_item,
      self.lane_change_factor_item,
      self.advanced_lane_positioning_toggle,
      self.lanefull_mode_toggle,
    ]

  def _on_toggle_changed(self, _):
    # Re-evaluate UI state when a toggle changes (keeps selected button synced and enabled state correct)
    self.update_settings()

  def _on_predicted_curvature_selected(self, index: int):
    try:
      v = self._pc_values[index]
      ui_state.params.put("PredictedCurvatureBlendRatio", str(v))
    except Exception:
      # defensive: ignore invalid index
      pass

  def _on_lane_change_factor_selected(self, index: int):
    try:
      v = self._lc_values[index]
      ui_state.params.put("LaneChangeFactor", str(v))
    except Exception:
      pass

  def update_settings(self):
    pass
