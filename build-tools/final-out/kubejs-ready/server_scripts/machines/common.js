ServerEvents.tags('block', event => {
  event.add('minecraft:mineable/pickaxe', ['wasteland:copper_casing', 'wasteland:electrum_casing', 'wasteland:glass_casing'])
  event.add('minecraft:mineable/axe', ['wasteland:wooden_casing'])
})

ServerEvents.recipes((event) => {
  event.shaped(
    'wasteland:wooden_casing',
    [
      'CBC',
      'BAB',
      'CBC'
    ],
    {
      A: '#minecraft:logs',
      B: '#minecraft:planks',
      C: '#forge:rods/wooden'
    }
  )

  event.shaped(
    '4x wasteland:copper_casing',
    [
      ' B ',
      'BAB',
      ' B '
    ],
    {
      A: '#forge:plates/iron',
      B: '#forge:plates/copper'
    }
  )

  event.shaped(
    '4x wasteland:electrum_casing',
    [
      ' B ',
      'BAB',
      ' B '
    ],
    {
      A: '#forge:plates/iron',
      B: '#forge:plates/electrum'
    }
  )

  event.shaped(
    'wasteland:glass_casing',
    [
      ' S ',
      'SGS',
      ' S '
    ],
    {
      G: 'minecraft:glass',
      S: '#forge:rods/steel'
    }
  )
})