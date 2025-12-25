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
    # Ensure controls reflect current Params values and are enabled/disabled appropriately.
    # Many settings should only be changed while offroad; follow existing patterns used by other brands.
    is_offroad = ui_state.is_offroad()

    # Booleans - toggle_item_sp will read param automatically; just enable/disable based on offroad
    for toggle in (self.human_turn_reset_toggle, self.advanced_lane_positioning_toggle, self.lanefull_mode_toggle):
      toggle.action_item.set_enabled(is_offroad)

    # Predicted Curvature Blend Ratio - show selected button and enable only offroad
    try:
      raw_pc = ui_state.params.get("PredictedCurvatureBlendRatio") or "0.2"
      pc_val = float(raw_pc)
      pc_index = self._pc_values.index(round(pc_val, 2)) if round(pc_val, 2) in self._pc_values else 0
    except Exception:
      pc_index = 0
    self.predicted_curvature_item.action_item.set_selected_button(pc_index)
    self.predicted_curvature_item.action_item.set_enabled(is_offroad)

    # Lane Change Factor - same handling
    try:
      raw_lc = ui_state.params.get("LaneChangeFactor") or "0.5"
      lc_val = float(raw_lc)
      lc_index = self._lc_values.index(round(lc_val, 2)) if round(lc_val, 2) in self._lc_values else 0
    except Exception:
      lc_index = 0
    self.lane_change_factor_item.action_item.set_selected_button(lc_index)
    self.lane_change_factor_item.action_item.set_enabled(is_offroad)
