ServerEvents.tags('block', event => {
  event.add('minecraft:mineable/axe', ['wasteland:bird_feeder'])
})

ServerEvents.recipes((event) => {
  event.shaped(
    'wasteland:bird_feeder',
    [
      'SSS',
      'F F',
      'SSS'
    ],
    {
      F: 'minecraft:oak_fence',
      S: 'minecraft:stripped_oak_log'
    }
  )

  event.recipes.wasteland.bird_feeder()
    .id("wasteland:bluejay")
    .duration(200)
    .chance(0.0, builder => builder
      .inputEntities([
        JsonIO.of(
          {
            count: 1,
            value: { entityType: "naturalist:bluejay" }
          }
        )
      ])
    )
    .chance(0.5, builder => builder
      .inputItems("enchanted:rowan_berries")
    )
    .chance(0.25, builder => builder
      .outputItems("farmersdelight:straw")
    )
    .chance(0.10, builder => builder
      .outputItems("minecraft:feather")
    )
  
  event.recipes.wasteland.bird_feeder()
    .id("wasteland:canary")
    .duration(200)
    .chance(0.0, builder => builder
      .inputEntities([
        JsonIO.of(
          {
            count: 1,
            value: { entityType: "naturalist:canary" }
          }
        )
      ])
    )
    .chance(0.5, builder => builder
      .inputItems("enchanted:rowan_berries")
    )
    .chance(0.25, builder => builder
      .outputItems("farmersdelight:straw")
    )
    .chance(0.10, builder => builder
      .outputItems("minecraft:feather")
    )
  
    event.recipes.wasteland.bird_feeder()
    .id("wasteland:cardinal")
    .duration(200)
    .chance(0.0, builder => builder
      .inputEntities([
        JsonIO.of(
          {
            count: 1,
            value: { entityType: "naturalist:cardinal" }
          }
        )
      ])
    )
    .chance(0.5, builder => builder
      .inputItems("enchanted:rowan_berries")
    )
    .chance(0.25, builder => builder
      .outputItems("farmersdelight:straw")
    )
    .chance(0.10, builder => builder
      .outputItems("minecraft:feather")
    )

    event.recipes.wasteland.bird_feeder()
    .id("wasteland:finch")
    .duration(200)
    .chance(0.0, builder => builder
      .inputEntities([
        JsonIO.of(
          {
            count: 1,
            value: { entityType: "naturalist:finch" }
          }
        )
      ])
    )
    .chance(0.5, builder => builder
      .inputItems("enchanted:rowan_berries")
    )
    .chance(0.25, builder => builder
      .outputItems("farmersdelight:straw")
    )
    .chance(0.10, builder => builder
      .outputItems("minecraft:feather")
    )

    event.recipes.wasteland.bird_feeder()
    .id("wasteland:parrot")
    .duration(200)
    .chance(0.0, builder => builder
      .inputEntities([
        JsonIO.of(
          {
            count: 1,
            value: { entityType: "minecraft:parrot" }
          }
        )
      ])
    )
    .chance(0.5, builder => builder
      .inputItems("enchanted:rowan_berries")
    )
    .chance(0.20, builder => builder
      .outputItems("minecraft:bamboo")
    )
    .chance(0.10, builder => builder
      .outputItems("minecraft:feather")
    )
    .chance(0.02, builder => builder
      .outputItems("fruitsdelight:durian_sapling")
    )

    event.recipes.wasteland.bird_feeder()
    .id("wasteland:robin")
    .duration(200)
    .chance(0.0, builder => builder
      .inputEntities([
        JsonIO.of(
          {
            count: 1,
            value: { entityType: "naturalist:robin" }
          }
        )
      ])
    )
    .chance(0.5, builder => builder
      .inputItems("enchanted:rowan_berries")
    )
    .chance(0.20, builder => builder
      .outputItems("farmersdelight:straw")
    )
    .chance(0.10, builder => builder
      .outputItems("minecraft:feather")
    )
    .chance(0.02, builder => builder
      .outputItems("fruitsdelight:apple_sapling")
      .outputItems("fruitsdelight:pear_sapling")
    )

    event.recipes.wasteland.bird_feeder()
    .id("wasteland:sparrow")
    .duration(200)
    .chance(0.0, builder => builder
      .inputEntities([
        JsonIO.of(
          {
            count: 1,
            value: { entityType: "naturalist:sparrow" }
          }
        )
      ])
    )
    .chance(0.5, builder => builder
      .inputItems("enchanted:rowan_berries")
    )
    .chance(0.25, builder => builder
      .outputItems("farmersdelight:straw")
    )
    .chance(0.10, builder => builder
      .outputItems("minecraft:feather")
    )
    .chance(0.02, builder => builder
      .outputItems("naturalist:caterpillar")
    )

    event.recipes.wasteland.bird_feeder()
    .id("wasteland:shima_enaga")
    .duration(200)
    .chance(0.0, builder => builder
      .inputEntities([
        JsonIO.of(
          {
            count: 1,
            value: { entityType: "crittersandcompanions:shima_enaga" }
          }
        )
      ])
    )
    .chance(0.5, builder => builder
      .inputItems("enchanted:rowan_berries")
    )
    .chance(0.25, builder => builder
      .outputItems("farmersdelight:straw")
    )
    .chance(0.10, builder => builder
      .outputItems("minecraft:feather")
    )
})