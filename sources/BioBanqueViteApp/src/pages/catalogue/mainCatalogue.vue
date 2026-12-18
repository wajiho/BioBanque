<script setup>
import item from './item.vue';
import { computed, ref, onMounted, onBeforeUnmount, watch } from 'vue';
import TomSelect from 'tom-select';
import 'tom-select/dist/css/tom-select.css'

const api_url = import.meta.env.VITE_API_URL
let thematiqueTomSelect, maladieTomSelect

const maladie_data = ref([])
const selected_thematique = ref('')
const selected_maladie = ref('')
const thematiqueSelect = ref(null)
const maladieSelect = ref(null)
const import_date = ref(null)

const current_data = computed(() => {
    return maladie_data.value.filter(item => {
        const matchThematique =
            !selected_thematique.value ||
            item.thematique_nom === selected_thematique.value

        const matchMaladie =
            !selected_maladie.value ||
            item.maladie_libelle === selected_maladie.value

        return matchThematique && matchMaladie
    })
})

// Synchroniser les select
watch(selected_thematique, (new_thematique) => {
    if (maladieTomSelect === undefined)
        return

    maladieTomSelect.clear() // enleve la maladie sélectionnée
    maladieTomSelect.clearOptions()

    // on affiche toutes les maladies dans la thématique sélectionnée
    const new_options = maladie_data.value
        .filter((e) => new_thematique === "" || e.thematique_nom === new_thematique)
        .map((e) => ({ value: e.maladie_libelle, text: e.maladie_libelle }))
    maladieTomSelect.addOptions(new_options)

})

onMounted(async () => {
    // Init tom-select
    const basic_config = {
        maxOptions: null,
        maxItems: 1,
        plugins: {
            clear_button: { title: '' }
        },
        clearAfterSelect: true,
        refreshThrottle: 100,
    }
    thematiqueTomSelect = new TomSelect(thematiqueSelect.value, {
        ...basic_config,
        placeholder: 'Sélectionner une thématique',
    })

    maladieTomSelect = new TomSelect(maladieSelect.value, {
        ...basic_config,
        placeholder: 'Sélectionner une maladie',
    })

    try {
        const resp = await fetch(api_url + '/maladie')
        const data = await resp.json()
        maladie_data.value = data.maladie_list
        const date = new Date(data.import_date)
        import_date.value = date.toLocaleDateString("fr-FR", { month: "long", year: "numeric" })


        thematiqueTomSelect.addOptions(maladie_data.value.map((e) => ({ value: e.thematique_nom, text: e.thematique_nom })))
        maladieTomSelect.addOptions(maladie_data.value.map((e) => ({ value: e.maladie_libelle, text: e.maladie_libelle })))

    } catch (error) {
        console.error(error)
    }
})

onBeforeUnmount(() => {
    thematiqueTomSelect.destroy()
    maladieTomSelect.destroy()
})
</script>

<template>
    <div id="main-content">
        <span>Données de {{ import_date }}</span>
        <div id="filtre-wrapper">
            <div>
                <label for="search-thematique">Recherche par thématique</label>
                <select ref="thematiqueSelect" v-model="selected_thematique" id="search-thematique">
                </select>
            </div>
            <div>
                <label for="search-maladie">Recherche par maladie</label>
                <select ref="maladieSelect" v-model="selected_maladie" id="search-maladie">
                </select>
            </div>
        </div>
        <div id="maladie-wrapper">
            <item v-for="data in current_data" :item_data="data">
            </item>
            <p v-if="current_data.length === 0">Aucune maladie trouvée</p>
        </div>
    </div>
</template>

<style scoped>
label {
    white-space: nowrap;
}

#filtre-wrapper {
    display: flex;
    gap: 1rem;
    margin-top: 1rem;
}

#filtre-wrapper>div {
    width: 50%;
}

#maladie-wrapper {
    margin-top: 1rem;
    display: flex;
    flex-wrap: wrap;
    gap: 1rem;
}

/* Style sur TomSelect */
:deep(.ts-control .item) {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
</style>
