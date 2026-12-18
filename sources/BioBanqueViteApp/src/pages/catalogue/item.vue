<script setup>
import { type_color } from '@/stores/types';
const props = defineProps({
    item_data: Object
})
</script>

<template>
    <div class="card">
        <span class="text-maladie">{{ item_data.maladie_libelle }}</span>
        <p class="text-echantillon">{{ item_data.nb_echantillons }} échantillon(s)</p>
        <div class="types-wrapper">
            <div v-for="type in item_data.types_echantillons" class="type">
                <span class="type-box" :style="{ backgroundColor: type_color[type] ?? 'black' }"></span>
                <span class="type-text">{{ type }}</span>
            </div>
        </div>
        <RouterLink :to="'/maladie/' + item_data.maladie_libelle" class="router-link">
            Voir détails
        </RouterLink>
    </div>
</template>

<style scoped>
.card {
    border: solid 1px #e4e5ea;
    width: 400px;
    min-height: 250px;
    padding: 1rem;
    display: flex;
    flex-direction: column;
    border-top: solid 5px var(--primary-color);
    border-radius: 2%;
}

.router-link {
    align-self: flex-end;
    margin-top: auto;
}

.text-maladie {
    font-weight: bold;
}

.text-echantillon {
    color: var(--tertiary-color);
    margin-top: 0.5rem;
}

.type {
    display: flex;
    gap: 0.2rem;
    align-items: center;
}
</style>