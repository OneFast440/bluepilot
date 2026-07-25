import pyray as rl

from openpilot.selfdrive.ui.mici.onroad.torque_bar import TorqueBar
from openpilot.selfdrive.ui.bp.onroad.torque_bar_state_bp import TorqueBarStateBP
from openpilot.selfdrive.ui.ui_state import ui_state


class TorqueBarBP(TorqueBarStateBP, TorqueBar):
  """BluePilot Mici torque bar with shared BP torque-state math.

  Rendering stays inherited from Mici, while the update math is shared with the
  TICI BP renderer.
  """

  def _render(self, rect: rl.Rectangle) -> None:
    # BluePilot: respect the Steering Arc toggle (TorqueBar param) like the TICI
    # renderer does; demo instances (settings previews) always render.
    if not ui_state.torque_bar and not self._demo:
      return
    super()._render(rect)

  def _update_state(self):
    if self._demo:
      return

    try:
      self._update_torque_filter_bp()
    except (KeyError, AttributeError):
      pass
