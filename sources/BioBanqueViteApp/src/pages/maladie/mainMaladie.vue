<script setup>
import { onMounted, ref } from 'vue';
import { useRoute } from 'vue-router';
import { type_color } from '@/stores/types';
import barChart from './barChart.vue';

const api_url = import.meta.env.VITE_API_URL

const route = useRoute()

const maladie_data = ref({})

onMounted(async () => {
    try {
        const resp = await fetch(api_url + '/maladie/' + route.params.maladie_libelle)
        const data = await resp.json()
        maladie_data.value = data

    } catch (error) {
        console.error(error)
    }
})

</script>

<template>
    <div id="main-content">
        <div id="general-info" class="card">
            <h1>{{ maladie_data.maladie_libelle }}</h1>
            <p id="text-echantillon">{{ maladie_data.nb_echantillons }} échantillons au total</p>
        </div>

        <div :class="['card', { 'no-informations': (!maladie_data.informations) }]" id="chart-wrapper">
            <h2>Répartition par type d'échantillon</h2>
            <barChart :barData="maladie_data.data ?? []" />
        </div>

        <div v-if="maladie_data.informations" class="card" id="infos">
            <h2>Informations</h2>
            <p>{{ maladie_data.informations }}</p>
        </div>

        <div class="card" id="tableau-wrapper">
            <h2>Détail chiffré</h2>
            <table>
                <thead>
                    <tr>
                        <th>Type d'échantillon</th>
                        <th>Nombre</th>
                        <th>Pourcentage</th>
                        <th>Patients distincts</th>
                    </tr>
                </thead>
                <tbody>
                    <tr v-for="e in maladie_data.data">
                        <td> <span class="type-box" :style="{ backgroundColor: type_color[e.type] ?? 'black' }"></span>
                            {{ e.type }}
                        </td>
                        <td>{{ e.nb_echantillons }}</td>
                        <td>{{ e.pourcentage }} %</td>
                        <td>{{ e.nb_patients_distincts }}</td>
                    </tr>
                </tbody>
            </table>
        </div>

        <div id="button-wrapper">
            <RouterLink :to="{ name: 'demande', query: { maladie_libelle: maladie_data.maladie_libelle } }"
                class="router-link">
                Demander un devis</RouterLink>
            <RouterLink :to="{ name: 'contact' }" class="router-link">Contacter le CRB</RouterLink>
        </div>
    </div>

</template>

<style scoped>
h1 {
    font-size: larger;
    margin: auto;
}

h2 {
    font-size: medium;
    margin: 0 auto 1rem 0;
}

table {
    width: 100%;
}

th {
    text-align: left;
    color: var(--tertiary-color);
}

.card {
    border: solid 1px #e4e5ea;
    padding: 0.5rem;
    border-radius: 2%;
}

.router-link {
    font-weight: bold;
    font-family: "FuturaStdHeavy", sans-serif;
}

.no-informations {
    grid-column: span 2;
}

#main-content {
    display: grid;
    grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
    grid-template-rows: auto minmax(200px, auto) auto auto;
    gap: 1rem;
}

#general-info {
    grid-column: span 2;
}

#text-echantillon {
    margin: auto;
    color: var(--tertiary-color);
}

#chart-wrapper {
    grid-row: span 2;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    min-height: 300px;
}

#chart-wrapper h2 {
    margin-bottom: 0;
}

#infos {
    grid-row: span 2;
}

#tableau-wrapper {
    grid-row: span 2;
}

#button-wrapper {
    display: flex;
    justify-content: space-around;
    gap: 1rem;
}

@media screen and (max-width: 1000px) {
    #main-content {
        display: flex;
        flex-direction: column;
    }
}
</style>