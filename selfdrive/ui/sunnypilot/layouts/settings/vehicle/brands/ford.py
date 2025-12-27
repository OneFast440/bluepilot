from openpilot.selfdrive.ui.sunnypilot.layouts.settings.vehicle.brands.base import BrandSettings
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.sunnypilot.widgets.list_view import toggle_item_sp, multiple_button_item_sp
from common.params import Params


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

    # Ensure canonical BluePilot persistent param exists and has a default
    params = Params()
    try:
      if params.get("FordPrefSendHandsFreeCanMsg") is None:
        params.put_bool("FordPrefSendHandsFreeCanMsg", False)
    except Exception:
      # defensive: some Params implementations may raise or return bytes
      try:
        val = params.get("FordPrefSendHandsFreeCanMsg")
        if val is None:
          params.put_bool("FordPrefSendHandsFreeCanMsg", False)
      except Exception:
        pass

    # Map this toggle to the canonical BluePilot param the carcontroller expects
    self.hands_free_ui_toggle = toggle_item_sp(
      tr("BluePilot: Enable Hands-Free UI"),
      tr("Enables hands-free UI for supported vehicles."),
      param="FordPrefSendHandsFreeCanMsg",
      callback=self._on_hands_free_toggled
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
    
  def _on_toggle_changed(self, _):
    # Re-evaluate UI state when a toggle changes (keeps selected button synced and enabled state correct)
    self.update_settings()

  def _on_hands_free_toggled(self, checked):
    # Persist to the canonical system Params() so bluepilot/carcontroller sees it.
    params = Params()
    try:
      params.put_bool("FordPrefSendHandsFreeCanMsg", bool(checked))
    except Exception:
      # fallback: write bytes
      try:
        params.put("FordPrefSendHandsFreeCanMsg", b"1" if checked else b"0")
      except Exception:
        pass

    # Trigger UI refresh if needed
    self._on_toggle_changed(None)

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

  def update_settings(self):
    # If your toggle widget doesn't auto-bind to the param you can explicitly sync here:
    # params = Params()
    # try:
    #   val = params.get_bool("FordPrefSendHandsFreeCanMsg")
    # except Exception:
    #   raw = params.get("FordPrefSendHandsFreeCanMsg")
    #   val = (raw == b"1")
    # try:
    #   self.hands_free_ui_toggle.setChecked(val)
    # except Exception:
    #   pass
    pass
