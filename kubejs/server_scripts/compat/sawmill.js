ServerEvents.recipes(event => {
 
  //Thermal Sawmill log compatibility
  let tmilltags = ['botania:dreamwood','botania:livingwood','minecraft:pale_oak','minecraft:poplar','tconstruct:enderbark','upgrade_aquatic:driftwood','upgrade_aquatic:river','enchanted:alder','enchanted:hawthorn','enchanted:rowan', 
	'environmental:willow', 'environmental:pine', 'environmental:plum', 'environmental:wisteria', 
	'atmospheric:rosewood', 'atmospheric:morado', 'atmospheric:yucca', 'atmospheric:laurel', 'atmospheric:aspen', 'atmospheric:kousa', 'atmospheric:grimwood'
  ]  

  const tmilltag = (count, output, input) => {
	event.custom({
	  'type':'thermal:sawmill',
	  'ingredient':{'tag': input},
	  'result':[{'item':output,'count':count},{'item':'thermal:sawdust','chance':1.25}],
	  'energy':1000,
	  'experience':0.15
	})
  }
  const tmillitem = (count, output, input) => {
	event.custom({
	  'type':'thermal:sawmill',
	  'ingredient':{'item': input},
	  'result':[{'item':output,'count':count},{'item':'thermal:sawdust','chance':1.25}],
	  'energy':1000,
	  'experience':0.15
	})
  }

  tmillitem(3,'minecraft:bamboo_planks','minecraft:bamboo_block')
  tmilltag(6,'ars_nouveau:archwood_planks','forge:logs/archwood')
  tmilltags.forEach(header => {
	tmilltag(6,`${header}_planks`,`${header}_logs`)
  })

  // Mekanism Sawmill compatibility
  let mektags = ['botania:dreamwood','botania:livingwood','minecraft:pale_oak','minecraft:poplar','tconstruct:bloodshroom','tconstruct:enderbark','tconstruct:greenheart','tconstruct:skyroot','upgrade_aquatic:driftwood','upgrade_aquatic:river','enchanted:alder','enchanted:hawthorn','enchanted:rowan',
	'environmental:willow', 'environmental:pine', 'environmental:plum', 'environmental:wisteria', 
	'atmospheric:rosewood', 'atmospheric:morado', 'atmospheric:yucca', 'atmospheric:laurel', 'atmospheric:aspen', 'atmospheric:kousa', 'atmospheric:grimwood'
  ]
  
    const mekmill = (count, output, input) => {
	event.custom({
	  'type':'mekanism:sawing',
	  'input':{
		'ingredient':{
		  'tag':input
		}
	  },
	  'mainOutput':{
		'count':count,
		'item':output
	  },
	  'secondaryChance':0.25,
	  'secondaryOutput':{
		'item':'thermal:sawdust'
	  }
	})
  }
  
  mekmill(6,'ars_nouveau:archwood_planks','forge:logs/archwood')
  mekmill(6,'thermal:rubberwood_planks','forge:rubberwood_logs')
  mektags.forEach(header => {
	mekmill(6,`${header}_planks`,`${header}_logs`)
  })
  
  //Immersive Engineering Sawmill compatibility
  let logs_for_ie = ['minecraft:pale_oak','minecraft:poplar','thermal:rubberwood','tconstruct:bloodshroom','tconstruct:enderbark','tconstruct:greenheart','tconstruct:skyroot','upgrade_aquatic:river',
	'environmental:willow', 'environmental:pine', 'environmental:plum', 'environmental:wisteria', 
	'atmospheric:morado', 'atmospheric:yucca', 'atmospheric:laurel', 'atmospheric:aspen', 'atmospheric:kousa'
  ]
  let stripped_for_ie = ['minecraft:stripped_pale_oak','minecraft:stripped_poplar','thermal:stripped_rubberwood','tconstruct:stripped_bloodshroom','tconstruct:stripped_enderbark','tconstruct:stripped_greenheart','tconstruct:stripped_skyroot','upgrade_aquatic:stripped_river',
	'environmental:stripped_willow', 'environmental:stripped_pine', 'environmental:stripped_plum', 'environmental:stripped_wisteria', 
	'atmospheric:stripped_morado', 'atmospheric:stripped_yucca', 'atmospheric:stripped_laurel', 'atmospheric:stripped_aspen', 'atmospheric:stripped_kousa'
  ]
  let ars_logs_for_ie = ['ars_nouveau:green_archwood','ars_nouveau:blue_archwood','ars_nouveau:purple_archwood','ars_nouveau:red_archwood']
  let ars_stripped_for_ie = ['ars_nouveau:stripped_green_archwood','ars_nouveau:stripped_blue_archwood','ars_nouveau:stripped_purple_archwood','ars_nouveau:stripped_red_archwood']
  
  
  //item lists separated due to extra complexity of IE sawmill's recipe
  
    const iemill2step = (count,output,input,stripped) => {
	  event.custom({
	  'type':'immersiveengineering:sawmill',
	  'energy':1600,
	  'input':{
		'item':input
	  },
	  'result':{
		'count':count,
		'item':output
	  },
	  'secondaries':[{
		'output':{'tag':'forge:dusts/wood'},
		'stripping':true},
		{'output':{'tag':'forge:dusts/wood'},
		'stripping':false
	  }],
	  'stripped':{'item':stripped}
	  })
  }
  const iemill1step = (count,output,input1,input2) => {
	event.custom({
		'type':'immersiveengineering:sawmill',
		'energy':800,
		'input':[
			{'item':input1},{'item':input2}
		],
		'result':{
			'count':count,
			'item':output
		},
		'secondaries':[{
			'output':{
				'tag':'forge:dusts/wood'
			},
			'stripping':false
		}]
	})
  }
  
  	for (let i = 0; i < logs_for_ie.length; i++) {
	  let h1 = logs_for_ie[i]
	  let h2 = stripped_for_ie[i]
	  iemill2step(6,`${h1}_planks`,`${h1}_log`,`${h2}_log`)
	  iemill2step(6,`${h1}_planks`,`${h1}_wood`,`${h2}_wood`)
	  iemill1step(6,`${h1}_planks`,`${h2}_log`,`${h2}_wood`)
	}
	
	//Ars recipe separated to account for the fact that all the logs result in the same plank
  	for (let i = 0; i < ars_logs_for_ie.length; i++) {
	  let h1 = ars_logs_for_ie[i]
	  let h2 = ars_stripped_for_ie[i]
	  iemill2step(6,`ars_nouveau:archwood_planks`,`${h1}_log`,`${h2}_log`)
	  iemill2step(6,`ars_nouveau:archwood_planks`,`${h1}_wood`,`${h2}_wood`)
	  iemill1step(6,`ars_nouveau:archwood_planks`,`${h2}_log`,`${h2}_wood`)
	}
  //Driftwood from Upgrade Aquatic doesn't fit the naming convention for the "Wood" item, so needs a separate set of recipes
  iemill2step(6,'upgrade_aquatic:driftwood_planks','upgrade_aquatic:driftwood_log','upgrade_aquatic:stripped_driftwood_log')
  iemill2step(6,'upgrade_aquatic:driftwood_planks','upgrade_aquatic:driftwood','upgrade_aquatic:stripped_driftwood')
  iemill1step(6,'upgrade_aquatic:driftwood_planks','upgrade_aquatic:stripped_driftwood_log','upgrade_aquatic:driftwood')

  // Botania has a different naming convention for wood blocks
  iemill2step(6,'botania:livingwood_planks','botania:livingwood_log','botania:stripped_livingwood_log')
  iemill2step(6,'botania:livingwood_planks','botania:livingwood','botania:stripped_livingwood')
  iemill1step(6,'botania:livingwood_planks','botania:livingwood','botania:stripped_livingwood')
  
  iemill2step(6,'botania:dreamwood_planks','botania:dreamwood_log','botania:stripped_dreamwood_log')
  iemill2step(6,'botania:dreamwood_planks','botania:dreamwood','botania:stripped_dreamwood')
  iemill1step(6,'botania:dreamwood_planks','botania:dreamwood','botania:stripped_dreamwood')
  
  iemill2step(6,'atmospheric:rosewood_planks','atmospheric:rosewood_log','atmospheric:stripped_rosewood_log')
  iemill2step(6,'atmospheric:rosewood_planks','atmospheric:rosewood','atmospheric:stripped_rosewood')
  iemill1step(6,'atmospheric:rosewood_planks','atmospheric:rosewood','atmospheric:stripped_rosewood')
  
  iemill2step(6,'atmospheric:grimwood_planks','atmospheric:grimwood_log','atmospheric:stripped_grimwood_log')
  iemill2step(6,'atmospheric:grimwood_planks','atmospheric:grimwood','atmospheric:stripped_grimwood')
  iemill1step(6,'atmospheric:grimwood_planks','atmospheric:grimwood','atmospheric:stripped_grimwood')

  // Enchanted has no wood blocks
  iemill2step(6,'enchanted:alder_planks','enchanted:alder_log','enchanted:stripped_alder_log')
  iemill1step(6,'enchanted:alder_planks','enchanted:alder_log','enchanted:stripped_alder_log')
  
  iemill2step(6,'enchanted:hawthorn_planks','enchanted:hawthorn_log','enchanted:stripped_hawthorn_log')
  iemill1step(6,'enchanted:hawthorn_planks','enchanted:hawthorn_log','enchanted:stripped_hawthorn_log')
  
  iemill2step(6,'enchanted:rowan_planks','enchanted:rowan_log','enchanted:stripped_rowan_log')
  iemill1step(6,'enchanted:rowan_planks','enchanted:rowan_log','enchanted:stripped_rowan_log')
})