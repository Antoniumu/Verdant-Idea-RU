JEIAddedEvents.registerCategories((event) => {
    const guiHelper = event.data.jeiHelpers.guiHelper
    event.custom("kubejs:grow_from_compost", (category) => {
        category.title("Компост")
                .background(guiHelper.createBlankDrawable(120, 76))
                .icon(guiHelper.createDrawableItemStack(Item.of('wasteland:compost')))
                .isRecipeHandled((recipe) => {
                    return global["verifyRecipe"](category.jeiHelpers, recipe);
                })
                .handleLookup((builder, recipe, focuses) => {
                    global["handleLookup"](category.jeiHelpers, builder, recipe, focuses);
                })
                .setDrawHandler((recipe, recipeSlotsView, guiGraphics, mouseX, mouseY) => {
                    global["renderCompost"](category.jeiHelpers, recipe, recipeSlotsView, guiGraphics, mouseX, mouseY);
                })
    })
})

global["verifyRecipe"] = (jeiHelpers, recipe) => {
    if (!recipe || !recipe.data) return false;
    return Array.isArray(recipe.data.items) && recipe.data.items.length > 0 && !!recipe.data.ecosystem;
}

global["handleLookup"] = (jeiHelpers, builder, recipe, focuses) => {
    builder.addSlot("INPUT", 27, 35).addItemStack(Item.of('minecraft:grass')).setSlotName("input")
    builder.addInvisibleIngredients("INPUT").addItemStack(Item.of('wasteland:compost'))
    builder.addSlot("OUTPUT", 76, 35)
           .addItemStacks(recipe.data.items.map(id => Item.of(id)))
           .setSlotName("output")
}

global["renderCompost"] = (jeiHelpers, recipe, recipeSlotsView, guiGraphics, mouseX, mouseY) => {
    guiGraphics.drawWordWrap(Client.font, Text.darkGray('Используйте компост, чтобы вырастить растения из травы.'), 5, 5, 120, 0);
    guiGraphics.blit("wasteland:textures/gui/compost_particles.png", 53, 36, 0, 0, 16, 16, 16, 16)
    guiGraphics.drawWordWrap(Client.font, Text.darkGray(`Экосистема: ${recipe.data.ecosystem}`), 5, 58, 120, 0);
}

let ecosystem_saplings = [
    {
        ecosystem: 'Умеренная',
        items: ['minecraft:oak_sapling', 'minecraft:birch_sapling', 'minecraft:dark_oak_sapling']
    },
    {
        ecosystem: 'Холодная',
        items: ['minecraft:oak_sapling', 'minecraft:spruce_sapling', 'minecraft:birch_sapling']
    },
    {
        ecosystem: 'Тёплая',
        items: ['minecraft:oak_sapling', 'minecraft:acacia_sapling']
    },
    {
        ecosystem: 'Тропическая',
        items: ['minecraft:oak_sapling', 'minecraft:jungle_sapling', 'minecraft:mangrove_propagule']
    },
    {
        ecosystem: 'Морская',
        items: ['minecraft:oak_sapling', 'upgrade_aquatic:river_sapling']
    }
]

JEIAddedEvents.registerRecipes((event) => {
    const category = event.custom("kubejs:grow_from_compost")
    ecosystem_saplings.forEach(entry => {
        category.add(entry)
    })
})