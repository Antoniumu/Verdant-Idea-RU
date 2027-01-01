ServerEvents.recipes(event => {
  // Farmer's Delight Cutting Board log & wood stripping compatibility
  const fdStrip = (input, stripped) => {
    event.custom({
      type: 'farmersdelight:cutting',
      ingredients: [
        { item: input }
      ],
      result: [
        { item: stripped },
        { item: 'farmersdelight:tree_bark' }
      ],
      sound: 'minecraft:item.axe.strip',
      tool: [
        {
          type: 'farmersdelight:tool_action',
          action: 'axe_strip'
        },
        {
          tag: 'minecraft:axes'
        }
      ]
    })
  }

  // Standard naming
  let fd_standard_trees = [
    'minecraft:pale_oak', 'minecraft:poplar',
    'thermal:rubberwood',
    'tconstruct:bloodshroom', 'tconstruct:enderbark', 'tconstruct:greenheart', 'tconstruct:skyroot',
    'upgrade_aquatic:river',
    'environmental:willow', 'environmental:pine', 'environmental:plum', 'environmental:wisteria',
    'atmospheric:morado', 'atmospheric:yucca', 'atmospheric:laurel', 'atmospheric:aspen', 'atmospheric:kousa', 
    'ars_nouveau:green_archwood', 'ars_nouveau:blue_archwood', 'ars_nouveau:purple_archwood', 'ars_nouveau:red_archwood'
  ]

  fd_standard_trees.forEach(tree => {
    let [ns, name] = tree.split(':')
    fdStrip(`${ns}:${name}_log`, `${ns}:stripped_${name}_log`)
    fdStrip(`${ns}:${name}_wood`, `${ns}:stripped_${name}_wood`)
  })

  // Special naming for wood blocks (no "_wood" suffix)
  let fd_special_wood_trees = [
    'upgrade_aquatic:driftwood',
    'botania:livingwood',
    'botania:dreamwood',
	'atmospheric:grimwood',
	'atmospheric:rosewood',
  ]

  fd_special_wood_trees.forEach(tree => {
    let [ns, name] = tree.split(':')
    fdStrip(`${ns}:${name}_log`, `${ns}:stripped_${name}_log`)
    fdStrip(`${ns}:${name}`, `${ns}:stripped_${name}`)
  })

  // Enchanted (logs only, no wood blocks)
  let fd_log_only_trees = [
    'enchanted:alder',
    'enchanted:hawthorn',
    'enchanted:rowan'
  ]

  fd_log_only_trees.forEach(tree => {
    let [ns, name] = tree.split(':')
    fdStrip(`${ns}:${name}_log`, `${ns}:stripped_${name}_log`)
  })
})