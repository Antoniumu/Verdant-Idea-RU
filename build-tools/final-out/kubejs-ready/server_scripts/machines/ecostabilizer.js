ServerEvents.tags('block', event => {
  event.add('minecraft:mineable/pickaxe', ['wasteland:ecostabilizer', 'wasteland:improved_ecostabilizer'])
})

ServerEvents.tags('item', event => {
  event.add('wasteland:ecostabilizer_fertilizers', ['wasteland:weak_essence', 'wasteland:verdant_essence', 'kubejs:industrial_fertilizer', 'kubejs:arid_fertilizer', 'kubejs:badlands_fertilizer', 'kubejs:coarse_fertilizer', 'kubejs:muddy_fertilizer', '#wasteland:seed_mixes'])

  event.add('wasteland:seed_mixes', [
    'kubejs:meadow_seed_mix', 'kubejs:swamp_seed_mix', 'kubejs:dense_forest_seed_mix',
    'kubejs:taiga_seed_mix', 'kubejs:tundra_seed_mix', 'kubejs:polar_seed_mix',
    'kubejs:desert_seed_mix', 'kubejs:badlands_seed_mix', 'kubejs:savanna_seed_mix',
    'kubejs:mangrove_swamp_seed_mix', 'kubejs:bamboo_jungle_seed_mix', 'kubejs:rainforest_seed_mix',
  ])
})

ServerEvents.recipes((event) => {
  event.shaped(
    'wasteland:ecostabilizer',
    [
      'SSS',
      'RGR',
      'SSS'
    ],
    {
      G: 'pncepcb:primitive_finished_pcb',
      R: 'mysticalagriculture:prudentium_essence',
      S: '#forge:plates/copper'
    }
  )

  event.remove({id: 'mbd2:mbd_gadgets'})
  event.shaped(
    'mbd2:mbd_gadgets',
    [
      ' S ',
      'SRS',
      ' S '
    ],
    {
      R: 'pncepcb:primitive_finished_pcb',
      S: '#forge:plates/iron'
    }
  )

  event.shaped(
    'wasteland:biodiversity_scanner',
    [
      ' S ',
      'CRC',
      ' S '
    ],
    {
      C: '#forge:plates/copper',
      R: 'pncepcb:primitive_finished_pcb',
      S: '#forge:plates/iron'
    }
  )

  event.shaped(
    'wasteland:improved_ecostabilizer',
    [
      'SSS',
      'PEP',
      'SSS'
    ],
    {
      E: 'wasteland:ecostabilizer',
      P: 'pneumaticcraft:printed_circuit_board',
      S: '#forge:plates/electrum'
    }
  )

  event.recipes.wasteland.ecostabilizer()
    .id("wasteland:weak_essence")
    .duration(200)
    .inputItems("wasteland:weak_essence")

  event.recipes.wasteland.ecostabilizer()
    .id("wasteland:verdant_essence")
    .duration(200)
    .inputItems("wasteland:verdant_essence")

  event.recipes.wasteland.ecostabilizer()
    .id("wasteland:industrial_fertilizer")
    .duration(200)
    .inputItems("kubejs:industrial_fertilizer")

  event.recipes.wasteland.ecostabilizer()
    .id("wasteland:arid_fertilizer")
    .duration(200)
    .inputItems("kubejs:arid_fertilizer")

  event.recipes.wasteland.ecostabilizer()
    .id("wasteland:badlands_fertilizer")
    .duration(200)
    .inputItems("kubejs:badlands_fertilizer")

  event.recipes.wasteland.ecostabilizer()
    .id("wasteland:coarse_fertilizer")
    .duration(200)
    .inputItems("kubejs:coarse_fertilizer")

  event.recipes.wasteland.ecostabilizer()
    .id("wasteland:muddy_fertilizer")
    .duration(200)
    .inputItems("kubejs:muddy_fertilizer")

  event.recipes.wasteland.ecostabilizer()
    .id("wasteland:seed_mixes")
    .duration(200)
    .inputItems("#wasteland:seed_mixes")
})