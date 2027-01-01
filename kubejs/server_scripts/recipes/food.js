ServerEvents.tags('item', event => {
  event.add('forge:eggs', ['#c:eggs'])
})

ServerEvents.recipes(event => {
  event.replaceInput({input: "minecraft:egg"}, "minecraft:egg", "#forge:eggs")

  event.remove({id: 'bucketlib:cake'})
  event.remove({id: 'minecraft:cake'})
  event.remove({id: 'naturalist:cake'})
  event.remove({id: 'bucketlib:farmersdelight/wheat_dough_from_water'})
  event.remove({id: 'minecraft:pumpkin_pie'})
  event.remove({id: 'naturalist:pumpkin_pie'})
})