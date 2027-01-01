const BaseWateringCanItem = Java.loadClass('com.blakebr0.cucumber.item.BaseWateringCanItem')
const FakeBlock = Java.loadClass('wasteland.common.block.FakeBlock')
const BlockItem = Java.loadClass('net.minecraft.world.item.BlockItem')
const Properties = Java.loadClass('net.minecraft.world.item.Item$Properties')
const SeedMixItem = Java.loadClass('wasteland.common.item.SeedMixItem')
const FertilizerItem = Java.loadClass('wasteland.common.item.FertilizerItem')

let floral_dinner
let overflowing_nectar

StartupEvents.registry('block', event => {
  floral_dinner = event.createCustom('floral_dinner', () => new FakeBlock())
  overflowing_nectar = event.createCustom('overflowing_nectar', () => new FakeBlock())
})

StartupEvents.registry('item', event => {
  event.create('ender_alloy')

  event.createCustom('wooden_watering_can', () => new BaseWateringCanItem(3, 0.15))
  
  event.create('sawdust_soup').food(food => food.hunger(5).saturation(0.5).eaten(eaten => eaten.player.give('minecraft:bowl'))).maxStackSize(16)

  event.create('inconspicuous_visor')

  event.create('fish_bones')

  event.create('sky_steel')

  event.create('stale_cod').food(food => food.hunger(2).saturation(0.25).effect('hunger', 200, 0, 1))
  event.create('stale_salmon').food(food => food.hunger(2).saturation(0.25).effect('hunger', 200, 0, 1))

  event.create('ochre_shard')
  event.create('ochre_prism')
  event.create('ochre_nucleus')
  
  event.create('pearlescent_shard')
  event.create('pearlescent_prism')
  event.create('pearlescent_nucleus')
  
  event.create('verdant_shard')
  event.create('verdant_prism')
  event.create('verdant_nucleus')

  event.createCustom('amethyst_fertilizer', () => new FertilizerItem("AMETHYST"))
  event.createCustom('industrial_fertilizer', () => new FertilizerItem("INDUSTRIAL"))
  event.createCustom('arid_fertilizer', () => new FertilizerItem("ARID"))
  event.createCustom('badlands_fertilizer', () => new FertilizerItem("BADLANDS"))
  event.createCustom('muddy_fertilizer', () => new FertilizerItem("MUD"))
  event.createCustom('coarse_fertilizer', () => new FertilizerItem("COARSE"))
  event.create('organic_fertilizer')

  event.create('organic_binder')
  event.create('iron_scrap')

  event.createCustom('floral_dinner', () => new BlockItem(floral_dinner.get(), new Properties()))
  event.createCustom('overflowing_nectar', () => new BlockItem(overflowing_nectar.get(), new Properties()))

  event.create('string_mesh').maxDamage(228)
  event.create('silk_mesh').maxDamage(108)

  // Reuse Empty Primitive PCB as a custom item not to deal with removing the etching recipe
  event.create('wooden_plate').texture('pncepcb:item/primitive_empty_pcb')
  
  event.create('moss_clump')
  event.create('pale_moss_clump')
  
  event.create('clipper_module')
  event.create('air_filter_module')
  event.create('cold_module')
  event.create('temperate_module')
  event.create('tropical_module')
  event.create('warm_module')
  
  // Temperate Seed Mixes
  event.createCustom('meadow_seed_mix', () => new SeedMixItem()
    .add('minecraft:grass', 20, 3, 14)
    .add('minecraft:bush', 15, 3, 10)
    .add('minecraft:cornflower', 10, 3, 8)
    .add('minecraft:sunflower', 10, 3, 10)
    .add('minecraft:red_tulip', 3, 3, 8)
    .add('minecraft:orange_tulip', 3, 3, 8)
    .add('minecraft:white_tulip', 3, 3, 8)
    .add('minecraft:pink_tulip', 3, 3, 8)
  )
  // event.create('swamp_seed_mix')
  // event.create('dense_forest_seed_mix')
  
  // Cold Seed Mixes
  event.createCustom('taiga_seed_mix', () => new SeedMixItem()
    .add('minecraft:fern', 20, 3, 12)
    .add('minecraft:grass', 10, 3, 10)
    .add('environmental:cup_lichen', 10, 2, 8, 'land', 'cups')
    .add('environmental:violet', 10, 3, 8)
    .add('minecraft:sweet_berry_bush', 10, 3, 8)
  )
  event.createCustom('tundra_seed_mix', () => new SeedMixItem()
    .add('minecraft:bush', 5, 3, 14)
    .add('minecraft:grass', 5, 3, 14)
    .add('minecraft:red_shrub', 4, 2, 6)
    .add('atmospheric:golden_growths', 5, 3, 8)
    .addTall('environmental:dwarf_spruce', 'environmental:dwarf_spruce_plant', 4, 3, 12, 1, 3)
  // event.create('polar_seed_mix')
  )

  // Warm Seed Mixes
  event.createCustom('desert_seed_mix', () => new SeedMixItem()
    .add('atmospheric:arid_sprouts', 20, 3, 14)
    .add('minecraft:dead_bush', 10, 4, 7)
    .add('minecraft:cactus', 15, 3, 6)
    .add('atmospheric:agave', 10, 3, 8)
    .add('atmospheric:yucca_flower', 10, 3, 8)
  )
  event.createCustom('badlands_seed_mix', () => new SeedMixItem()
    .add('minecraft:dead_bush', 5, 3, 14)
    .add('atmospheric:barrel_cactus', 5, 3, 6, 'land', 'age')
    .add('minecraft:short_dry_grass', 5, 3, 14)
    .add('atmospheric:firethorn', 5, 3, 14)
    .add('atmospheric:gilia', 5, 3, 14)
  )
  // event.create('savanna_seed_mix')
  
  // Tropical Seed Mixes
  event.createCustom('mangrove_swamp_seed_mix', () => new SeedMixItem()
    .add('minecraft:grass', 20, 3, 14)
    .add('minecraft:firefly_bush', 10, 3, 6)
    .add('minecraft:blue_orchid', 10, 3, 8)
    .add('minecraft:small_dripleaf', 10, 3, 8, 'shallow_water')
    .add('minecraft:lily_pad', 10, 3, 6, 'water_surface')
    .add('atmospheric:water_hyacinth', 10, 3, 8, 'floating_water')
  )
  // event.create('bamboo_jungle_seed_mix')
  // event.create('rainforest_seed_mix')

  event.create('skeletal_treat')
  event.create('zombrew')
  event.create('roasted_feather')
})