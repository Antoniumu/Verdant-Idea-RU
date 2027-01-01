ServerEvents.tags('block', event => {
  event.add('minecraft:mineable/pickaxe', ['wasteland:seed_mixer'])
})

ServerEvents.recipes((event) => {
  event.shaped(
    'wasteland:seed_mixer',
    [
      'SRS',
      'SGS',
      'SSS'
    ],
    {
      G: 'pneumaticcraft:printed_circuit_board',
      R: 'minecraft:hopper',
      S: '#forge:plates/electrum'
    }
  )

  event.recipes.wasteland.seed_mixer()
    .id("wasteland:meadow_seed_mix")
    .duration(400)
    .perTick(r => r.inputFE(20))
    .inputItems("minecraft:cornflower")
    .inputItems("minecraft:dandelion")
    .inputItems("minecraft:grass")
    .outputItems("3x kubejs:meadow_seed_mix")

  event.recipes.wasteland.seed_mixer()
    .id("wasteland:taiga_seed_mix")
    .duration(400)
    .perTick(r => r.inputFE(20))
    .inputItems("minecraft:fern")
    .inputItems("environmental:cup_lichen")
    .inputItems("minecraft:sweet_berries")
    .inputItems("environmental:violet")
    .outputItems("3x kubejs:taiga_seed_mix")

  event.recipes.wasteland.seed_mixer()
    .id("wasteland:desert_seed_mix")
    .duration(400)
    .perTick(r => r.inputFE(20))
    .inputItems("atmospheric:arid_sprouts")
    .inputItems("atmospheric:agave")
    .inputItems("minecraft:cactus")
    .inputItems("atmospheric:yucca_flower")
    .outputItems("3x kubejs:desert_seed_mix")
  event.recipes.wasteland.seed_mixer()
    .id("wasteland:badlands_seed_mix")
    .duration(400)
    .perTick(r => r.inputFE(40))
    .inputItems("minecraft:short_dry_grass")
    .inputItems("atmospheric:barrel_cactus")
    .inputItems("atmospheric:gilia")
    .inputItems("atmospheric:firethorn")
    .outputItems("3x kubejs:badlands_seed_mix")

  event.recipes.wasteland.seed_mixer()
    .id("wasteland:mangrove_swamp_seed_mix")
    .duration(400)
    .perTick(r => r.inputFE(20))
    .inputItems("atmospheric:water_hyacinth")
    .inputItems("minecraft:lily_pad")
    .inputItems("minecraft:firefly_bush")
    .inputItems("minecraft:blue_orchid")
    .outputItems("3x kubejs:mangrove_swamp_seed_mix")
})