StartupEvents.registry('fluid', event => {
  event.create('empowered_biodiesel')
    .thinTexture(0x743a34)
    .bucketColor(0x743a34)
    .displayName('Обогащённый биодизель')

  event.create('molten_dense_plastic')
    .thickTexture(0x777777)
    .bucketColor(0x777777)
    .displayName('Расплавленный плотный пластик')
  
  event.create('industrial_fertilizer_solution')
    .thinTexture(0xaa9c8d)
    .bucketColor(0xaa9c8d)
    .displayName('Раствор промышленного удобрения')

  event.create('organic_fertilizer_solution')
    .thinTexture(0x228267)
    .bucketColor(0x228267)
    .displayName('Раствор органического удобрения')
  
  event.create('nitrate_slurry')
    .thinTexture(0x6F4E37)
    .bucketColor(0x6F4E37)
    .displayName('Нитратная взвесь')
  
  event.create('filtered_water')
    .thinTexture(0x2389da)
    .bucketColor(0x2389da)
    .displayName('Фильтрованная вода')
  
  event.create('purified_water')
    .thinTexture(0x1ca3ec)
    .bucketColor(0x1ca3ec)
    .displayName('Очищенная вода')
    // Additional tier colors 5abcd8, 74ccf4 
})