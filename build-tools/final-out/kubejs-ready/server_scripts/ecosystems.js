ServerEvents.tags('block', event => {
  event.add('wasteland:temperate_saplings', ['minecraft:oak_sapling', 'minecraft:birch_sapling', 'minecraft:dark_oak_sapling'])
  event.add('wasteland:cold_saplings', ['minecraft:oak_sapling', 'minecraft:spruce_sapling', 'minecraft:birch_sapling'])
  event.add('wasteland:warm_saplings', ['minecraft:oak_sapling', 'minecraft:acacia_sapling'])
  event.add('wasteland:tropical_saplings', ['minecraft:oak_sapling', 'minecraft:jungle_sapling', 'minecraft:mangrove_propagule'])
  event.add('wasteland:marine_saplings', ['minecraft:oak_sapling', 'upgrade_aquatic:river_sapling'])
  
  event.add('wasteland:task/basic_temperate_trees', ['minecraft:oak_log', 'minecraft:birch_log', 'minecraft:dark_oak_log'])
  event.add('wasteland:task/basic_marine_trees', ['minecraft:oak_log', 'upgrade_aquatic:river_log'])

  // Common Tasks
  event.add('wasteland:task/rowan_trees', ['enchanted:rowan_log', 'enchanted:rowan_leaves'])
  event.add('wasteland:task/podzol', ['minecraft:podzol', 'environmental:podzol_path'])
  event.add('wasteland:task/grass', ['minecraft:grass_block', 'botania:dry_grass', 'botania:golden_grass', 'botania:vivid_grass', 'botania:scorched_grass', 'botania:infused_grass', 'botania:mutated_grass'])
  event.add('wasteland:task/soil', ['minecraft:dirt', 'minecraft:coarse_dirt', 'minecraft:rooted_dirt', '#wasteland:task/grass', 'minecraft:podzol', 'minecraft:mycelium', 'atmospheric:crustose', 'minecraft:dirt_path', 'environmental:podzol_path', 'environmental:mycelium_path', 'atmospheric:crustose_path', 'environmental:dirt_path'])
  event.add('wasteland:task/rich_soil', ['farmersdelight:rich_soil', 'farmersdelight:rich_soil_farmland'])
  event.add('wasteland:task/pale_moss', ['minecraft:pale_moss_block', 'minecraft:pale_moss_carpet'])
  event.add('wasteland:task/pioneer_flowers', ['minecraft:dandelion', 'minecraft:poppy', 'minecraft:azure_bluet'])

  // Temperate Ecosystem Tasks
  //
  // Groundwork Stage
  event.add('wasteland:task/temperate/basic_trees', ['minecraft:oak_log', 'minecraft:oak_leaves', 'minecraft:birch_log', 'minecraft:birch_leaves', 'minecraft:dark_oak_log', 'minecraft:dark_oak_leaves'])
  // Biomass Stage: Meadow
  event.add('wasteland:task/temperate/meadow_trees', ['minecraft:cherry_log', 'minecraft:cherry_leaves', 'environmental:plum_log', 'environmental:cheerful_plum_leaves', 'environmental:plum_leaves', 'environmental:moody_plum_leaves'])
  event.add('wasteland:task/temperate/meadow_flowers', ['minecraft:cornflower', 'minecraft:oxeye_daisy', 'minecraft:allium', 'environmental:dianthus'])
  event.add('wasteland:task/temperate/tulips', ['minecraft:red_tulip', 'minecraft:orange_tulip', 'minecraft:white_tulip', 'minecraft:pink_tulip'])
  event.add('wasteland:task/temperate/wisteria', ['environmental:wisteria_log', 'environmental:wisteria_leaves', 'environmental:pink_wisteria_leaves', 'environmental:purple_wisteria_leaves', 'environmental:blue_wisteria_leaves', 'environmental:white_wisteria_leaves', 'environmental:pink_hanging_wisteria_leaves', 'environmental:purple_hanging_wisteria_leaves', 'environmental:blue_hanging_wisteria_leaves', 'environmental:white_hanging_wisteria_leaves'])
  event.add('wasteland:task/temperate/meadow_plants', ['minecraft:bush', 'minecraft:grass', 'minecraft:tall_grass'])
  // Habitation Stage: Swamp
  // Biosphere Stage: Dense Forest
  
  // Cold Ecosystem Tasks
  //
  // Groundwork Stage
  event.add('wasteland:task/cold/basic_trees', ['minecraft:oak_log', 'minecraft:oak_leaves', 'minecraft:spruce_log', 'minecraft:spruce_leaves', 'minecraft:birch_log', 'minecraft:birch_leaves'])
  // Biomass Stage: Taiga
  event.add('wasteland:task/cold/taiga_trees', ['environmental:pine_log', 'environmental:pine_leaves'])
  event.add('wasteland:task/cold/taiga_flowers', ['environmental:violet'])
  event.add('wasteland:task/cold/berry_bushes', ['minecraft:sweet_berry_bush'])
  event.add('wasteland:task/cold/taiga_plants', ['minecraft:fern', 'minecraft:large_fern', 'environmental:cup_lichen'])
  // Habitation Stage: Tundra
  // Biosphere Stage: Polar Fields

  // Warm Ecosystem Tasks
  //
  // Groundwork Stage
  event.add('wasteland:task/warm/basic_trees', ['minecraft:oak_log', 'minecraft:oak_leaves', 'minecraft:acacia_log', 'minecraft:acacia_leaves'])
  // Biomass Stage: Desert
  event.add('wasteland:task/warm/desert_sand', ['minecraft:sand', 'atmospheric:arid_sand'])
  event.add('wasteland:task/warm/cactus', ['minecraft:cactus', 'minecraft:cactus_flower'])
  event.add('wasteland:task/warm/desert_trees', ['atmospheric:yucca_log', 'atmospheric:yucca_leaves', 'atmospheric:yucca_flower', 'atmospheric:tall_yucca_flower'])
  event.add('wasteland:task/warm/desert_plants', ['atmospheric:agave'])
  // Habitation Stage: Badlands
  event.add('wasteland:task/warm/badlands_sand', ['minecraft:red_sand', 'atmospheric:red_arid_sand'])
  event.add('wasteland:task/warm/terracotta', ['#minecraft:terracotta'])
  event.add('wasteland:task/warm/barrel_cactus', ['atmospheric:barrel_cactus'])
  event.add('wasteland:task/warm/badlands_trees', ['atmospheric:grimwood_log', 'atmospheric:grimwood_leaves', 'atmospheric:laurel_log', 'atmospheric:dry_laurel_leaves'])
  event.add('wasteland:task/warm/badlands_plants', ['atmospheric:firethorn', 'atmospheric:gilia'])
  // Biosphere Stage: Savanna
  
  // Tropical Ecosystem Tasks
  //
  // Groundwork Stage
  event.add('wasteland:task/tropical/basic_trees', ['minecraft:oak_log', 'minecraft:oak_leaves', 'minecraft:jungle_log', 'minecraft:jungle_leaves', 'minecraft:mangrove_log', 'minecraft:mangrove_leaves', 'minecraft:mangrove_roots'])
  // Biomass Stage: Mangrove Swamp
  event.add('wasteland:task/tropical/mud', ['minecraft:mud', 'minecraft:muddy_mangrove_roots'])
  event.add('wasteland:task/tropical/mangrove_swamp_trees', ['atmospheric:laurel_log', 'atmospheric:laurel_leaves'])
  event.add('wasteland:task/tropical/mangrove_swamp_flowers', ['minecraft:blue_orchid'])
  event.add('wasteland:task/tropical/mangrove_swamp_water_plants', ['minecraft:lily_pad', 'atmospheric:water_hyacinth'])
  event.add('wasteland:task/tropical/mangrove_swamp_plants', ['minecraft:firefly_bush'])
  // Habitation Stage: Bamboo Jungle
  // Biosphere Stage: Rainforest
})

ServerEvents.tags('entity_type', event => {
  event.add('wasteland:chickens', ['minecraft:chicken', 'minecraft:pig'])

  event.add('wasteland:temperate_fish', ['minecraft:cod'])
  event.add('wasteland:cold_fish', ['minecraft:cod', 'minecraft:salmon'])
  event.add('wasteland:warm_fish', ['minecraft:cod'])
  event.add('wasteland:tropical_fish', ['minecraft:cod'])
  event.add('wasteland:marine_fish', ['minecraft:cod'])

  event.add('wasteland:animal_group/birds', ['minecraft:parrot', 'naturalist:canary', 'naturalist:cardinal', 'naturalist:finch', 'naturalist:robin', 'naturalist:sparrow', 'naturalist:bluejay', 'crittersandcompanions:shima_enaga'])
  event.add('wasteland:animal_group/critters', ['crittersandcompanions:leaf_insect', 'naturalist:dragonfly', 'crittersandcompanions:weevil', 'crittersandcompanions:ladybug', 'crittersandcompanions:stag_beetle', 'crittersandcompanions:roly_poly', 'crittersandcompanions:snail', 'crittersandcompanions:stick_bug', 'crittersandcompanions:jumping_spider'])
  event.add('wasteland:animal_group/freshwater_fish', ['atmospheric:tetra', 'upgrade_aquatic:pike', 'upgrade_aquatic:perch', 'naturalist:catfish', 'crittersandcompanions:koi_fish', 'minecraft:salmon', 'naturalist:bass'])
  event.add('wasteland:animal_group/small_animals', ['minecraft:chicken', 'minecraft:rabbit', 'naturalist:duck'])
  event.add('wasteland:animal_group/reptiles', ['naturalist:lizard', 'naturalist:coral_snake', 'naturalist:snake', 'naturalist:rattlesnake'])
  event.add('wasteland:animal_group/rideable_animals', ['minecraft:horse', 'minecraft:donkey', 'minecraft:llama', 'minecraft:camel', 'environmental:zebra'])
  event.add('wasteland:animal_group/large_mammals', ['minecraft:cow', 'minecraft:pig', 'minecraft:sheep'])
  event.add('wasteland:animal_group/apex_predators', ['minecraft:wolf', 'minecraft:ocelot', 'minecraft:polar_bear', 'naturalist:bear', 'naturalist:rhino', 'naturalist:hippo', 'naturalist:elephant', 'naturalist:lion'])
})