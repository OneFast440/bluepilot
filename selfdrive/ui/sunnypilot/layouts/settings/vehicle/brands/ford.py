from openpilot.selfdrive.ui.sunnypilot.layouts.settings.vehicle.brands.base import BrandSettings
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.sunnypilot.widgets.list_view import toggle_item_sp, multiple_button_item_sp


class FordSettings(BrandSettings):
  def __init__(self):
    super().__init__()

    # Boolean toggles (bound directly to Params via param=...)
    self.human_turn_reset_toggle = toggle_item_sp(
      tr("BluePilot: Enable Human Turn Detection"),
      tr("If enabled, steering will reset so you don't fight the wheel making manual turns."),
      param="HumanTurnReset",
      callback=self._on_toggle_changed
    )

    self.advanced_lane_positioning_toggle = toggle_item_sp(
      tr("BluePilot: Enable Advanced Lane Positioning"),
      tr("Enable custom lane positioning."),
      param="EnableAdvancedLanePositioning",
      callback=self._on_toggle_changed
    )

    self.lanefull_mode_toggle = toggle_item_sp(
      tr("BluePilot: Enable Lanefull Mode"),
      tr("Enable Auto Lanefull Mode similar to legacy SunnyPilot."),
      param="EnableLanefullMode",
      callback=self._on_toggle_changed
    )

    if ui_state.params.get("FordHandsFreeUI") is None:
        ui_state.params.put_bool("FordHandsFreeUI", False)
    
    self.hands_free_ui_toggle = toggle_item_sp(
      tr("BluePilot: Enable Hands-Free UI"),
      tr("Enables hands-free UI for supported vehicles."),
      param="FordHandsFreeUI",
      callback=self._on_toggle_changed
    )

    # Predicted Curvature Blend Ratio (0.0 - 1.0 step 0.05)
    self._pc_values = [round(0.05 + i * 0.05, 2) for i in range(20)]
    pc_labels = [f"{v:.2f}" for v in self._pc_values]
    self.predicted_curvature_item = multiple_button_item_sp(
      tr("BluePilot: Predicted Curvature Blend Ratio"),
      tr("Adjust the blend ratio of predicted curvature"),
      pc_labels,
      button_width=160,
      callback=self._on_predicted_curvature_selected,
      param="PredictedCurvatureBlendRatio",
      inline=False
    )

    # Lane Change Factor (0.0 - 1.0 step 0.05)
    self._lc_values = [round(0.05 + i * 0.05, 2) for i in range(20)]  # 0.0 .. 1.00
    lc_labels = [f"{v:.2f}" for v in self._lc_values]
    self.lane_change_factor_item = multiple_button_item_sp(
      tr("BluePilot: Lane Change Factor High"),
      tr("Adjust lane change curvature aggressiveness (lower = slower)."),
      lc_labels,
      button_width=80,
      callback=self._on_lane_change_factor_selected,
      param="LaneChangeFactor",
      inline=False
    )

    # Order shown in Ford brand settings
    self.items = [
      self.hands_free_ui_toggle,
      self.human_turn_reset_toggle,
      self.predicted_curvature_item,
      self.lane_change_factor_item,
      self.advanced_lane_positioning_toggle,
      self.lanefull_mode_toggle,
    ]

  # Optional: migrate legacy param if it exists
    self._sync_legacy_hands_free_param()
    
  def _on_toggle_changed(self, _):
    # Re-evaluate UI state when a toggle changes (keeps selected button synced and enabled state correct)
    self.update_settings()

  def _on_predicted_curvature_selected(self, index: int):
    try:
      v = self._pc_values[index]
      clean_v = f"{v:.2f}"
      ui_state.params.put("PredictedCurvatureBlendRatio", clean_v)
    except (IndexError, Exception):
      # defensive: ignore invalid index
      pass

  def _on_lane_change_factor_selected(self, index: int):
    try:
      v = self._lc_values[index]
      clean_v = f"{v:.2f}"
      ui_state.params.put("LaneChangeFactor", clean_v)
    except (IndexError, Exception):
      pass
  
  def _sync_legacy_hands_free_param(self):
    """
    Optional safety: if an old EnableHandsFreeUI param exists,
    migrate it once to FordHandsFreeUI.
    """
    try:
      legacy = ui_state.params.get_bool("EnableHandsFreeUI")
      if legacy and not ui_state.params.get_bool("FordHandsFreeUI"):
        ui_state.params.put_bool("FordHandsFreeUI", True)
    except Exception:
      pass

  def update_settings(self):
    pass
