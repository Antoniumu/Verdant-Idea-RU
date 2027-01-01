ServerEvents.tags('block', event => {
  event.add('minecraft:mineable/pickaxe', ['ppfluids:fluid_pipe'])
})

ServerEvents.tags('item', event => {
  event.add('wasteland:floral_dinner_tulips', ['minecraft:white_tulip', 'minecraft:orange_tulip', 'minecraft:pink_tulip', 'minecraft:red_tulip'])
  event.add('wasteland:floral_dinner_orchid_allium', ['minecraft:blue_orchid', 'minecraft:allium'])
  event.add('wasteland:floral_dinner_white_flowers', ['minecraft:oxeye_daisy', 'minecraft:azure_bluet'])
  event.add('wasteland:floral_dinner_special', ['minecraft:torchflower', 'minecraft:lily_of_the_valley', 'minecraft:cornflower'])

  event.add('forge:dusts/niter', 'immersiveengineering:dust_saltpeter')
  event.add('forge:dusts/saltpeter', 'thermal:niter_dust')
})

ServerEvents.tags('fluid', event => {
  event.add('wasteland:fertilizer', ['kubejs:industrial_fertilizer_solution', 'kubejs:organic_fertilizer_solution'])

  event.add('wasteland:industrial_fertilizer', 'kubejs:industrial_fertilizer_solution')
  event.add('wasteland:organic_fertilizer', 'kubejs:organic_fertilizer_solution')
})

ServerEvents.recipes(event => {
  // Update pipe recipe
  event.remove({id: 'prettypipes:pipe'})
  event.shaped(
    '8x prettypipes:pipe',
    [
      ' R ',
      'SGS',
      ' C '
    ],
    {
      C: '#forge:plates/copper',
      G: '#forge:glass',
      R: 'minecraft:redstone',
      S: '#forge:rods/steel'
    }
  )

  event.remove({id: 'ppfluids:fluid_pipe_to_pipe'})
  event.remove({id: 'ppfluids:fluid_pipe'})
  event.shaped(
    '8x ppfluids:fluid_pipe',
    [
      ' L ',
      'SGS',
      ' C '
    ],
    {
      C: '#forge:plates/copper',
      G: '#forge:glass',
      L: 'minecraft:lapis_lazuli',
      S: '#forge:rods/steel'
    }
  )

  // Change item terminal recipe
  event.remove({id: 'prettypipes:item_terminal'})
  event.shaped(
    'prettypipes:item_terminal',
    [
      'SPS',
      'RCE',
      'SPS'
    ],
    {
      C: 'minecraft:chest',
      E: 'prettypipes:medium_extraction_module',
      P: 'minecraft:ender_pearl',
      R: 'prettypipes:medium_retrieval_module',
      S: '#forge:plates/steel'
    }
  )

  // Change crafting terminal recipe
  event.remove({id: 'prettypipes:crafting_terminal'})
  event.shaped(
    'prettypipes:crafting_terminal',
    [
      'CPC',
      'RTE',
      'CPC'
    ],
    {
      C: 'botania:crafty_crate',
      E: 'prettypipes:high_extraction_module',
      P: 'pneumaticcraft:printed_circuit_board',
      R: 'prettypipes:high_retrieval_module',
      T: 'prettypipes:item_terminal'
    }
  )

  // Update pipe pressurizer recipe
  event.replaceInput({id: 'prettypipes:pressurizer'}, 'minecraft:iron_ingot', 'pneumaticcraft:plastic')

  // Remove iron ore from tag filter module recipe
  event.replaceInput({id: 'prettypipes:tag_filter_modifier'}, '#minecraft:iron_ores', 'minecraft:raw_iron')

  // Functional storage changes
  event.replaceInput({id: "functionalstorage:linking_tool"}, "minecraft:diamond", "minecraft:lapis_lazuli")
  event.replaceInput({id: "functionalstorage:configuration_tool"}, "minecraft:emerald", "minecraft:green_dye")

  // Remove the warp stone recipe, which is implemented as a rite
  event.remove({id: 'waystones:warp_stone'})

  // Floral dinner
  event.custom({
    "type": "farmersdelight:cooking",
    "container": {
      "item": "minecraft:bowl"
    },
    "cookingtime": 200,
    "experience": 1.0,
    "ingredients": [
      {
        "item": "minecraft:dandelion"
      },
      {
        "item": "minecraft:poppy"
      },
      {
        "tag": "wasteland:floral_dinner_tulips"
      },
      {
        "tag": "wasteland:floral_dinner_orchid_allium"
      },
      {
        "tag": "wasteland:floral_dinner_white_flowers"
      },
      {
        "tag": "wasteland:floral_dinner_special"
      }
    ],
    "recipe_book_tab": "meals",
    "result": {
      "item": "kubejs:floral_dinner"
    }
  })

  // Weak essence recipe
  event.custom({
    "type": "enchanted:distilling",
    "cookTime": 300,
    "ingredients": [
      {
        "item": "enchanted:hint_of_rebirth"
      },
      {
        "item": "kubejs:overflowing_nectar"
      }
    ],
    "results": [
      {
        "item": "wasteland:weak_essence",
        "count": 32
      },
      {
        "item": "minecraft:bowl"
      }
    ]
  })

  event.replaceInput({id: 'immersiveengineering:crafting/watermill'}, '#forge:ingots/steel', 'immersiveengineering:stick_iron')

  // Change the end portal recipe
  event.remove({id: 'endportalrecipe:craftable_end_portal'})
  event.shaped(
    'minecraft:end_portal_frame',
    [
      "   ",
      "POP",
      "OOO"
    ],
    {
      O: 'minecraft:obsidian',
      P: 'botania:mana_pearl'
    }
  )

  // Add a recipe for sand from cracked sand in bottling machine
  event.custom({
    "type": "immersiveengineering:bottling_machine",
    "fluid": {
      "amount": 250,
      "tag": "minecraft:water"
    },
    "input": {
      "item": "wasteland:cracked_sand"
    },
    "results": [
      {
        "item": "minecraft:sand"
      }
    ]
  })

  event.remove({id: 'biomeblends:biome_blend'})

  event.shaped('kubejs:inconspicuous_visor', [
    "A A",
    "GGG",
    "SPS"
  ], {
    A: '#forge:rods/aluminum',
    G: 'botania:elf_glass_pane',
    P: 'pneumaticcraft:printed_circuit_board',
    S: 'enchanted:attuned_stone'
  })

  // Earthslime
  event.recipes.botania.petal_apothecary("tconstruct:earth_slime_grass_seeds", ["minecraft:slime_ball", "botania:lime_petal", "minecraft:slime_ball", "botania:lime_petal", "minecraft:slime_ball", "botania:lime_petal"])
  event.recipes.botania.petal_apothecary("tconstruct:earth_slime_sapling", ["minecraft:slime_ball", "botania:lime_petal", "minecraft:slime_ball", "minecraft:oak_sapling", "minecraft:slime_ball", "botania:lime_petal"])

  // Industrial Fertilizer
  event.custom({
    "type": "immersiveengineering:mixer",
    "energy": 3200,
    "fluid": {
      "amount": 500,
      "tag": "minecraft:water"
    },
    "inputs": [
      {
        "item": "wasteland:compost"
      }
    ],
    "result": {
      "amount": 1000,
      "fluid": "kubejs:nitrate_slurry"
    }
  })

  event.custom({
    type: "pneumaticcraft:thermo_plant",
    exothermic: false,
    fluid_input: {
      "type": "pneumaticcraft:fluid",
      "amount": 1000,
      "fluid": "kubejs:nitrate_slurry"
    },
    "item_output": {
      "item": "thermal:niter_dust"
    },
    "temperature": {
      "min_temp": 373
    }
  })
  
  event.custom({
    "type": "immersiveengineering:mixer",
    "energy": 3200,
    "fluid": {
      "amount": 200,
      "tag": "minecraft:water"
    },
    "inputs": [
      {
        "tag": "forge:dusts/niter"
      },
      {
        "tag": "forge:slag"
      },
      {
        "item": "minecraft:bone_meal"
      }
    ],
    "result": {
      "amount": 1000,
      "fluid": "kubejs:industrial_fertilizer_solution"
    }
  })

  event.custom({
    "type": "immersiveengineering:bottling_machine",
    "fluid": {
      "amount": 250,
      "tag": "wasteland:industrial_fertilizer"
    },
    "input": {
      "item": "minecraft:clay_ball"
    },
    "results": [
      {
        "item": "kubejs:industrial_fertilizer"
      }
    ]
  })

  event.shaped('wasteland:terraforming_drone', [
    " R ",
    "RFR",
    " R "
  ], {
    F: 'kubejs:industrial_fertilizer',
    R: 'pneumaticcraft:turbine_rotor'
  })

  // New fertilizer recipes
  event.shapeless('kubejs:arid_fertilizer', ['kubejs:industrial_fertilizer', 'minecraft:sand'])
  event.shapeless('kubejs:badlands_fertilizer', ['kubejs:industrial_fertilizer', 'minecraft:red_sand'])
  event.shapeless('kubejs:muddy_fertilizer', ['kubejs:industrial_fertilizer', 'minecraft:mud'])
  event.shapeless('kubejs:coarse_fertilizer', ['kubejs:industrial_fertilizer', 'minecraft:coarse_dirt'])

  event.custom({
    "type": "enchanted:witch_cauldron",
    "cookingColor": [
      26,
      71,
      35
    ],
    "finalColor": [
      62,
      128,
      78
    ],
    "ingredients": [
      {
        "item": "enchanted:mandrake_root"
      },
      {
        "item": "enchanted:reek_of_misfortune"
      },
      {
        "item": "minecraft:rotten_flesh"
      },
      {
        "item": "minecraft:rotten_flesh"
      },
      {
        "item": "minecraft:poisonous_potato"
      },
      {
        "item": "enchanted:hint_of_rebirth"
      }
    ],
    "power": 3000,
    "result": {
      "count": 1,
      "item": "kubejs:zombrew"
    }
  })
  
  event.custom({
    "type": "farmersdelight:cooking",
    "container": {
      "item": "minecraft:bowl"
    },
    "cookingtime": 200,
    "experience": 1.0,
    "ingredients": [
      {
        "item": "minecraft:bone"
      },
      {
        "item": "minecraft:bone"
      },
      {
        "item": "enchanted:quicklime"
      },
      {
        "item": "mysticalagriculture:soulium_dust"
      },
      {
        "item": "mysticalagriculture:soulium_dust"
      }
    ],
    "recipe_book_tab": "meals",
    "result": {
      "item": "kubejs:skeletal_treat"
    }
  })

  // Pasture seeds/grass obtainment
  event.remove({id: 'botania:mana_infusion/grass_seeds'})
  event.custom({
    "type": "enchanted:witch_cauldron",
    "cookingColor": [
      26,
      71,
      35
    ],
    "finalColor": [
      62,
      128,
      78
    ],
    "ingredients": [
      {
        "item": "minecraft:grass"
      },
      {
        "item": "wasteland:clover"
      },
      {
        "item": "enchanted:breath_of_the_goddess"
      },
      {
        "item": "enchanted:hint_of_rebirth"
      }
    ],
    "power": 0,
    "result": {
      "count": 1,
      "item": "botania:grass_seeds"
    }
  })

  // Podzol recipes should use plants tied to it
  event.remove({id: 'botania:mana_infusion/podzol_seeds'})
  event.recipes.botania.mana_infusion("botania:podzol_seeds", "minecraft:spruce_sapling", 2500)
  event.recipes.botania.mana_infusion("botania:podzol_seeds", "minecraft:bamboo", 5000)
  
  // Rework fume funnel recipe
  event.remove({id: 'enchanted:fume_funnel'})
  event.shaped('enchanted:fume_funnel', [
    "ADA",
    "A A",
    "CBC"
  ], {
    A: '#forge:plates/steel',
    B: 'minecraft:glowstone',
    C: 'immersiveengineering:steel_scaffolding_standard',
    D: 'minecraft:iron_bars'
  })

  // Make fumes obtainable across all land ecosystems
  event.custom({
    "type": "enchanted:byproduct",
    "ingredient": {
      "item": "mysticalagriculture:soulstone_smooth"
    },
    "result": {
      "item": "enchanted:hint_of_rebirth"
    }
  })
  event.smelting('kubejs:roasted_feather', 'minecraft:feather')
  event.custom({
    "type": "enchanted:byproduct",
    "ingredient": {
      "item": "minecraft:feather"
    },
    "result": {
      "item": "enchanted:breath_of_the_goddess"
    }
  })

  // Add ways to obtain new plants, flowers and saplings (some temporary)
  event.recipes.botania.mana_infusion("environmental:dianthus", "minecraft:oxeye_daisy", 500)
  event.recipes.botania.mana_infusion("environmental:violet", "minecraft:allium", 500)
  event.recipes.botania.mana_infusion("atmospheric:agave", "minecraft:blue_orchid", 500)
  event.recipes.botania.mana_infusion("atmospheric:water_hyacinth", "enchanted:water_artichoke", 500)
  event.recipes.botania.mana_infusion("minecraft:lily_pad", "minecraft:seagrass", 500)
  event.recipes.botania.mana_infusion("environmental:cup_lichen", "minecraft:glow_lichen", 500)
  event.recipes.botania.mana_infusion("minecraft:firefly_bush", "minecraft:blaze_powder", 500)
  
  event.recipes.botania.mana_infusion("minecraft:bush", "minecraft:dead_bush", 500, 'botania:alchemy_catalyst')
  event.recipes.botania.mana_infusion("minecraft:grass", "minecraft:bush", 500, 'botania:alchemy_catalyst')
  event.recipes.botania.mana_infusion("minecraft:fern", "minecraft:grass", 500, 'botania:alchemy_catalyst')
  event.recipes.botania.mana_infusion("minecraft:dead_bush", "minecraft:fern", 500, 'botania:alchemy_catalyst')

  event.recipes.botania.petal_apothecary("environmental:pine_sapling", ["botania:green_petal", "botania:green_petal", "botania:brown_petal", "enchanted:odour_of_purity"])
  event.recipes.botania.petal_apothecary("atmospheric:yucca_sapling", ["botania:lime_petal", "botania:white_petal", "botania:white_petal", "enchanted:odour_of_purity"])
  event.recipes.botania.petal_apothecary("minecraft:cherry_sapling", ["botania:pink_petal", "botania:pink_petal", "botania:brown_petal", "enchanted:odour_of_purity"])
  event.recipes.botania.petal_apothecary("atmospheric:laurel_sapling", ["botania:green_petal", "botania:lime_petal", "botania:lime_petal", "enchanted:odour_of_purity"])
  event.recipes.botania.petal_apothecary("atmospheric:green_aspen_sapling", ["botania:green_petal", "botania:green_petal", "botania:yellow_petal", "enchanted:odour_of_purity"])
  
  event.recipes.botania.petal_apothecary("environmental:plum_sapling", ["botania:pink_petal", "botania:pink_petal", "botania:magenta_petal", "enchanted:odour_of_purity"])
  event.recipes.botania.petal_apothecary("environmental:cheerful_plum_sapling", ["environmental:plum_sapling", "botania:pink_petal", "botania:pink_petal", "botania:white_petal"])
  event.recipes.botania.petal_apothecary("environmental:moody_plum_sapling", ["environmental:plum_sapling", "botania:pink_petal", "botania:pink_petal", "botania:red_petal"])

  event.recipes.botania.petal_apothecary("environmental:pink_wisteria_sapling", ["botania:pink_petal", "botania:pink_petal", "botania:green_petal", "enchanted:odour_of_purity"])
  event.recipes.botania.petal_apothecary("environmental:purple_wisteria_sapling", ["botania:purple_petal", "botania:purple_petal", "botania:green_petal", "enchanted:odour_of_purity"])
  event.recipes.botania.petal_apothecary("environmental:blue_wisteria_sapling", ["botania:light_blue_petal", "botania:light_blue_petal", "botania:green_petal", "enchanted:odour_of_purity"])
  event.recipes.botania.petal_apothecary("environmental:white_wisteria_sapling", ["botania:white_petal", "botania:white_petal", "botania:green_petal", "enchanted:odour_of_purity"])
})