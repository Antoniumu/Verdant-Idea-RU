const chipped_log_types = ['oak', 'dark_oak', 'spruce', 'jungle', 'birch', 'mangrove', 'cherry', 'acacia']
const rechiseled_slab_types = ['oak', 'dark_oak', 'spruce', 'jungle', 'birch', 'mangrove', 'cherry', 'acacia', 'bamboo', 'crimson', 'warped']

const coral_map = {
  '#upgrade_aquatic:tube_corals': ['minecraft:tube_coral', 'minecraft:tube_coral_fan'],
  '#upgrade_aquatic:brain_corals': ['minecraft:brain_coral', 'minecraft:brain_coral_fan'],
  '#upgrade_aquatic:bubble_corals': ['minecraft:bubble_coral', 'minecraft:bubble_coral_fan'],
  '#upgrade_aquatic:fire_corals': ['minecraft:fire_coral', 'minecraft:fire_coral_fan'],
  '#upgrade_aquatic:horn_corals': ['minecraft:horn_coral', 'minecraft:horn_coral_fan'],
  '#upgrade_aquatic:acan_corals': ['upgrade_aquatic:acan_coral', 'upgrade_aquatic:acan_coral_fan'],
  '#upgrade_aquatic:finger_corals': ['upgrade_aquatic:finger_coral', 'upgrade_aquatic:finger_coral_fan'],
  '#upgrade_aquatic:star_corals': ['upgrade_aquatic:star_coral', 'upgrade_aquatic:star_coral_fan'],
  '#upgrade_aquatic:moss_corals': ['upgrade_aquatic:moss_coral', 'upgrade_aquatic:moss_coral_fan'],
  '#upgrade_aquatic:petal_corals': ['upgrade_aquatic:petal_coral', 'upgrade_aquatic:petal_coral_fan'],
  '#upgrade_aquatic:branch_corals': ['upgrade_aquatic:branch_coral', 'upgrade_aquatic:branch_coral_fan'],
  '#upgrade_aquatic:rock_corals': ['upgrade_aquatic:rock_coral', 'upgrade_aquatic:rock_coral_fan'],
  '#upgrade_aquatic:pillow_corals': ['upgrade_aquatic:pillow_coral', 'upgrade_aquatic:pillow_coral_fan'],
  '#upgrade_aquatic:silk_corals': ['upgrade_aquatic:silk_coral', 'upgrade_aquatic:silk_coral_fan'],
  '#upgrade_aquatic:chrome_corals': ['upgrade_aquatic:chrome_coral', 'upgrade_aquatic:chrome_coral_fan']
}

const coral_tags = ['#upgrade_aquatic:tube_corals', '#upgrade_aquatic:brain_corals', '#upgrade_aquatic:bubble_corals', '#upgrade_aquatic:fire_corals', '#upgrade_aquatic:horn_corals', '#upgrade_aquatic:acan_corals',
  '#upgrade_aquatic:finger_corals', '#upgrade_aquatic:star_corals', '#upgrade_aquatic:moss_corals', '#upgrade_aquatic:petal_corals', '#upgrade_aquatic:branch_corals',
  '#upgrade_aquatic:rock_corals', '#upgrade_aquatic:pillow_corals', '#upgrade_aquatic:silk_corals', '#upgrade_aquatic:chrome_corals', '#upgrade_aquatic:prismarine_corals'
]

ServerEvents.tags('item', event => {
  event.add('wasteland:aquarium_flora', Object.keys(coral_map).concat(['#upgrade_aquatic:prismarine_corals', 'minecraft:seagrass', 'minecraft:kelp', 'minecraft:sea_pickle']))
})

ServerEvents.tags('block', event => {
  event.add('minecraft:mineable/axe', ['wasteland:aquarium', 'wasteland:wooden_item_port', 'wasteland:wooden_fluid_port'])
  event.add('wasteland:aquarium/base', ['#minecraft:logs', 'wasteland:wooden_item_port', 'wasteland:wooden_fluid_port'])
  event.add('wasteland:aquarium/base', chipped_log_types.map(log => `#chipped:${log}_log`))
  event.add('wasteland:aquarium/base', chipped_log_types.map(log => `#chipped:stripped_${log}_log`))
  
  event.add('wasteland:aquarium/glass', ['#forge:glass', '#chipped:glass'])
  
  event.add('wasteland:aquarium/top', ['#minecraft:wooden_slabs'])
  event.add('wasteland:aquarium/top', chipped_log_types.map(log => `#rechiseled:${log}_planks_slabs`))
})

ServerEvents.recipes((event) => {
  event.shaped(
    'wasteland:aquarium',
    [
      'SSS',
      'RGR',
      'SSS'
    ],
    {
      G: '#forge:plates/gold',
      R: 'minecraft:water_bucket',
      S: '#forge:plates/iron'
    }
  )

  Object.entries(coral_map).forEach(([tag, [coral, coralFan]]) => {
    const recipeName = coral.split(':')[1]

    event.recipes.wasteland.aquarium()
      .id(`wasteland:${recipeName}`)
      .duration(200)
      .priority(0)
      .inputFluids(Fluid.of('minecraft:water', 100))
      .inputItems("minecraft:bone_meal")
      .chance(0.0, builder => builder
        .inputItems(tag)
      )
      .chance(0.5, builder => builder
        .outputItems(coral)
      )
      .chance(0.5, builder => builder
        .outputItems(coralFan)
      )
  })

  event.recipes.wasteland.aquarium()
    .id("wasteland:prismarine_coral")
    .duration(200)
    .priority(0)
    .inputFluids(Fluid.of('minecraft:water', 100))
    .inputItems("minecraft:bone_meal")
    .chance(0.0, builder => builder
      .inputItems("#upgrade_aquatic:prismarine_corals")
    )
    .chance(0.4, builder => builder
      .outputItems("upgrade_aquatic:prismarine_coral")
    )
    .chance(0.4, builder => builder
      .outputItems("upgrade_aquatic:prismarine_coral_fan")
    )
    .chance(0.2, builder => builder
      .outputItems("upgrade_aquatic:prismarine_coral_shower")
    )

  event.recipes.wasteland.aquarium()
    .id("wasteland:test")
    .duration(200)
    .inputFluids(Fluid.of('minecraft:water', 100))
    .inputItems("minecraft:bone_meal")
    .chance(0.0, builder => builder
      .inputItems("minecraft:kelp")
      // .inputItems("minecraft:sea_pickle")
      // .inputItems("minecraft:seagrass")
    )
    // .chance(0.0, builder => builder
    //   .inputEntities([
    //     JsonIO.of(
    //       {
    //         count: 1,
    //         value: { entityType: "minecraft:cod" }
    //       }
    //     )
    //   ])
    // )
    // .chance(0.75, builder => builder
    //   .outputItems("minecraft:tube_coral")
    // )
    // .chance(0.25, builder => builder
    //   .outputItems("minecraft:tube_coral_fan")
    // )
    .outputItems("4x minecraft:kelp")
})