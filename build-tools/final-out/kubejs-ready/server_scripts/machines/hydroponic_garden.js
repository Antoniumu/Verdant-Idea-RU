ServerEvents.tags('block', event => {
  event.add('minecraft:mineable/pickaxe', ['wasteland:hydroponic_garden'])
})

ServerEvents.tags('item', event => {
  event.add('wasteland:hydroponic_garden_modules', ['kubejs:temperate_module', 'kubejs:warm_module', 'kubejs:cold_module', 'kubejs:tropical_module', 'kubejs:clipper_module', 'kubejs:air_filter_module'])
})

ServerEvents.recipes((event) => {
  event.shapeless('wasteland:hydroponic_garden', 'immersiveengineering:cloche')
  event.shaped(
    'wasteland:hydroponic_garden',
    [
      'SSS',
      'RGR',
      'SSS'
    ],
    {
      G: '#forge:plates/gold',
      R: 'minecraft:dirt',
      S: '#forge:plates/invar'
    }
  )

  // Upgrade modules
  event.shaped(
    'kubejs:temperate_module',
    [
      ' S ',
      'SCS',
      ' S '
    ],
    {
      C: 'minecraft:dark_oak_sapling',
      S: '#forge:plates/signalum'
    }
  )
  event.shaped(
    'kubejs:cold_module',
    [
      ' S ',
      'SCS',
      ' S '
    ],
    {
      C: 'minecraft:spruce_sapling',
      S: '#forge:plates/signalum'
    }
  )
  event.shaped(
    'kubejs:warm_module',
    [
      ' S ',
      'SCS',
      ' S '
    ],
    {
      C: 'minecraft:acacia_sapling',
      S: '#forge:plates/signalum'
    }
  )
  event.shaped(
    'kubejs:tropical_module',
    [
      ' S ',
      'SCS',
      ' S '
    ],
    {
      C: 'minecraft:jungle_sapling',
      S: '#forge:plates/signalum'
    }
  )
  event.shaped(
    'kubejs:air_filter_module',
    [
      ' S ',
      'SCS',
      ' S '
    ],
    {
      C: 'enchanted:fume_filter',
      S: '#forge:plates/enderium'
    }
  )
  event.shaped(
    'kubejs:clipper_module',
    [
      ' S ',
      'SCS',
      ' S '
    ],
    {
      C: 'agricraft:clipper',
      S: '#forge:plates/enderium'
    }
  )

  event.recipes.wasteland.hydroponic_garden()
    .id("wasteland:seeds")
    .duration(400)
    .perTick(r => r.inputFE(20))
    .inputFluids(Fluid.of('minecraft:water', 500))
    .chance(0, builder => builder
      .inputItems("agricraft:seed")
    )
})