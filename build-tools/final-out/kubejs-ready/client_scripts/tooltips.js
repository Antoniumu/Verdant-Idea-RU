function addDetails(event, itemId) {
    event.addAdvanced(itemId, (item, advanced, text) => {
        if (event.shift) {
            let translationKey = `tooltip.${item.id.replace(':', '.')}`
            text.add(1, Text.translate(translationKey).gray())
        } else {
            text.add(
                1, Text.translate('tooltip.wasteland.hold_shift', Text.keybind('key.sneak').gray()).darkGray()
            )
        }
    })
}

function addDetailsTranslation(event, itemId, translation_key) {
    event.addAdvanced(itemId, (item, advanced, text) => {
        if (event.shift) {
            text.add(1, Text.translate(translation_key).gray())
        } else {
            text.add(
                1, Text.translate('tooltip.wasteland.hold_shift', Text.keybind('key.sneak').gray()).darkGray()
            )
        }
    })
}

function addExtraDetails(event, item, text) {
    if (event.shift) {
        let translationKey = `tooltip.${item.id.replace(':', '.')}`
        text.add(1, Text.translate(translationKey).gray())
    } else {
        text.add(
            1, Text.translate('tooltip.wasteland.hold_shift', Text.keybind('key.sneak').gray()).darkGray()
        )
    }
}

ItemEvents.tooltip(event => {
    // Add seed tier to AgriCraft seed tooltips
    const cropRegistry = Java.loadClass("com.blakebr0.mysticalagriculture.api.MysticalAgricultureAPI").getCropRegistry()
    const HydroponicGarden = Java.loadClass("wasteland.common.block.HydroponicGarden")

    event.addAdvanced(Item.of('agricraft:seed'), (item, advanced, text) => {
        if (!item?.nbt?.genes?.species?.dom) 
            return

        let namespace = item.nbt.genes.species.dom.split(':')[0]
        let crop = cropRegistry.getCropByName(item.nbt.genes.species.dom.split(':')[1])

        if (namespace == "mysticalagriculture") {
            let tierName = String(crop.getTier().getName())
            let capitalizedTierName = tierName.charAt(0).toUpperCase() + tierName.slice(1)

            text.add(1, [
                Text.translate("tooltip.mysticalagriculture.tier", 
                    Text.of(capitalizedTierName)
                        .color(crop.getTier().getTextColor())).gray()
            ])
        }
    })

    event.add(/matc:.*_crystal/, Text.gray('Бесконечное использование'))

    event.add('kubejs:inconspicuous_visor', Text.gray('Не рассчитано на контакт с водой.'))

    // event.addAdvanced(Item.of('biomeblends:biome_blend'), (item, advanced, text) => {
    //     if (!item?.nbt?.blend_type) 
    //         return

    //     if (item.nbt.blend_type == "wasteland:verdant" || item.nbt.blend_type == 'wasteland:weak') {
    //         text.add(1, [
    //             Text.gray('Right-click on the ground to transform the nearby biomes.')
    //         ])
    //     }
    // })

    // event.add('botania:black_lotus', Text.gray('Throw into a non-empty mana pool for a bit of extra mana!'))
    // event.add('botania:blacker_lotus', Text.gray('Throw into a non-empty mana pool for a LOT of extra mana!'))

    HydroponicGarden.MODULE_EFFECTS.forEach((moduleId, effect) => {
        let itemId = moduleId.toString()
        let powerPct = Math.round(effect.powerIncrease() * 100)
        let waterPct = Math.round(effect.waterIncrease() * 100)

        event.addAdvanced(itemId, (item, advanced, text) => {
            addExtraDetails(event, item, text)

            if (powerPct > 0) {
                text.add(
                    Text.translate('tooltip.wasteland.energy_usage', Text.of(`+${powerPct}%`).red()).gray()
                )
            }

            if (waterPct > 0) {
                text.add(
                    Text.translate('tooltip.wasteland.water_usage', Text.of(`+${waterPct}%`).blue()).gray()
                )
            }
        })
    })

    addDetails(event, 'wasteland:weak_essence')
    addDetails(event, 'wasteland:verdant_essence')
    
    addDetails(event, 'kubejs:amethyst_fertilizer')
    addDetails(event, 'kubejs:industrial_fertilizer')
    addDetails(event, 'kubejs:arid_fertilizer')
    addDetails(event, 'kubejs:badlands_fertilizer')
    addDetails(event, 'kubejs:muddy_fertilizer')
    addDetails(event, 'kubejs:coarse_fertilizer')
    
    addDetailsTranslation(event, '#wasteland:seed_mixes', 'tooltip.wasteland.seed_mix')
    
    addDetails(event, 'wasteland:hydroponic_garden')
    addDetails(event, 'wasteland:ecostabilizer')
    addDetails(event, 'wasteland:improved_ecostabilizer')
    addDetails(event, 'wasteland:aquarium')
    addDetails(event, 'wasteland:terrarium')
    addDetails(event, 'wasteland:seed_mixer')
    addDetails(event, 'wasteland:strainer')
    addDetails(event, 'wasteland:bird_feeder')
    
    addDetails(event, 'wasteland:biodiversity_scanner')
})