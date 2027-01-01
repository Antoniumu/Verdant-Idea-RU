const $IGuiTexture = Java.loadClass('com.lowdragmc.lowdraglib.gui.texture.IGuiTexture')
const $TextTexture = Java.loadClass('com.lowdragmc.lowdraglib.gui.texture.TextTexture')
const $ProgressWidget = Java.loadClass('com.lowdragmc.lowdraglib.gui.widget.ProgressWidget')

MBDRecipeTypeEvents.onRecipeUI('wasteland:seed_mixer', e => {
  const bar = e.event.root.getFirstWidgetById('^@forge_energy_import_0$')
  if (!bar) return

  bar.setProgressSupplier(() => 1.0 - $ProgressWidget.JEIProgress.getAsDouble())

  const overlay = bar.getOverlay()
  if (overlay instanceof $TextTexture) {
      bar.setHoverTooltips([Component.literal(`Энергия: ${overlay.text}`)])
      bar.setOverlay($IGuiTexture.EMPTY)
  }
})