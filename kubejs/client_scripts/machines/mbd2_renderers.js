const Aquarium = Java.loadClass('wasteland.common.block.Aquarium')
const HydroponicGarden = Java.loadClass('wasteland.common.block.HydroponicGarden')

MBDMachineEvents.onRegisterCustomRenderers(event => {
  event.addRenderer('wasteland:aquarium', (blockEntity, partialTicks, stack, buffer, combinedLight, combinedOverlay, data) => {
    Aquarium.render(blockEntity, stack, buffer, combinedLight, combinedOverlay)
  })
  event.addRenderer('wasteland:hydroponic_garden', (blockEntity, partialTicks, stack, buffer, combinedLight, combinedOverlay, data) => {
    HydroponicGarden.render(blockEntity, stack, buffer, combinedLight, combinedOverlay)
  })
})