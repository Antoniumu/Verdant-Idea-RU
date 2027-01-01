ServerEvents.tags('block', event => {
  event.add('minecraft:mineable/pickaxe', ['wasteland:strainer'])
})

ServerEvents.recipes((event) => {
  event.shaped(
    'wasteland:strainer',
    [
      'SSS',
      'RGR',
      'SSS'
    ],
    {
      G: '#forge:plates/gold',
      R: 'minecraft:hopper',
      S: '#forge:plates/copper'
    }
  )

  event.recipes.wasteland.strainer()
    .id("wasteland:string_mesh")
    .priority(0)
    .isXEIHidden(true)
    .duration(200)
    .inputItemsDurability("kubejs:string_mesh")
    .chance(0.25, builder => builder
      .outputItems("minecraft:sand")
    )
    .chance(0.10, builder => builder
      .outputItems("minecraft:gravel")
    )

  event.recipes.wasteland.strainer()
    .id("wasteland:string_mesh_break")
    .priority(1)
    .duration(200)
    .inputItems("kubejs:string_mesh")
    .chance(0.25, builder => builder
      .outputItems("minecraft:sand")
    )
    .chance(0.10, builder => builder
      .outputItems("minecraft:gravel")
    )

  event.recipes.wasteland.strainer()
    .id("wasteland:silk_mesh")
    .priority(0)
    .isXEIHidden(true)
    .duration(200)
    .inputItemsDurability("kubejs:silk_mesh")
    .chance(0.25, builder => builder
      .outputItems("minecraft:sand")
    )
    .chance(0.10, builder => builder
      .outputItems("minecraft:gravel")
    )

  event.recipes.wasteland.strainer()
    .id("wasteland:silk_mesh_break")
    .priority(1)
    .duration(200)
    .inputItems("kubejs:silk_mesh")
    .chance(0.25, builder => builder
      .outputItems("minecraft:sand")
    )
    .chance(0.10, builder => builder
      .outputItems("crittersandcompanions:clam")
    )
})