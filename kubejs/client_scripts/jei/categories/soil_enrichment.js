const VanillaTypes = Java.loadClass('mezz.jei.api.constants.VanillaTypes')
const ArrayList = Java.loadClass('java.util.ArrayList')

JEIAddedEvents.registerCategories((event) => {
    const verifyRecipe = (jeiHelpers, recipe) => {
        if (!recipe) return false;
        if (!recipe.data) return false;

        return !(!recipe.data.input || !recipe.data.catalyst || !recipe.data.output);
    }

    const handleLookup = (jeiHelpers, builder, recipe, focuses) => {
        const catalystStacks = new ArrayList(Ingredient.of(recipe.data.catalyst).stacks)
        
        builder.addSlot("INPUT", 9, 26).addItemStack(Item.of(recipe.data.input)).setSlotName("input")
        builder.addSlot("RENDER_ONLY", 51, 41).addItemStacks(catalystStacks).setSlotName("catalyst")
        builder.addSlot("OUTPUT", 93, 26).addItemStack(Item.of(recipe.data.output)).setSlotName("output")
    }

    const renderBackground = (jeiHelpers, recipe, recipeSlotsView, guiGraphics, mouseX, mouseY) => {
        guiGraphics.blit("wasteland:textures/gui/soil_enrichment.png", 0, 0, 0, 0, 118, 59, 128, 128)
    }

    const guiHelper = event.data.jeiHelpers.guiHelper
    event.custom("kubejs:soil_enrichment", (category) => {
        category.title("Обогащение почвы")
                .background(guiHelper.createBlankDrawable(118, 59))
                .icon(guiHelper.createDrawableItemStack(Item.of('wasteland:depleted_soil')))
                .isRecipeHandled((recipe) => {
                    return verifyRecipe(category.jeiHelpers, recipe);
                })
                .handleLookup((builder, recipe, focuses) => {
                    handleLookup(category.jeiHelpers, builder, recipe, focuses);
                })
                .setDrawHandler((recipe, recipeSlotsView, guiGraphics, mouseX, mouseY) => {
                    renderBackground(category.jeiHelpers, recipe, recipeSlotsView, guiGraphics, mouseX, mouseY);
                })
    })
})

JEIAddedEvents.registerRecipes((event) => {
    event.custom('kubejs:soil_enrichment').add({input: 'wasteland:depleted_soil', catalyst: '#wasteland:depleted_soil_catalyst', output: 'wasteland:poor_soil'})
    event.custom('kubejs:soil_enrichment').add({input: 'wasteland:poor_soil', catalyst: '#wasteland:poor_soil_catalyst', output: 'wasteland:restoring_soil'})
    event.custom('kubejs:soil_enrichment').add({input: 'wasteland:restoring_soil', catalyst: '#wasteland:restoring_soil_catalyst', output: 'minecraft:dirt'})
})
