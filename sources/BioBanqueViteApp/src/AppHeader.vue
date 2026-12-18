<script setup>
import AppNav from './AppNav.vue';
import { useRoute } from 'vue-router';

const route = useRoute()
</script>

<template>
    <header>
        <a href="https://recherche.chu-lyon.fr/crb">
            <img src="/images/logo_recherche.jpg" alt="Logo des HCL, la recherche">
        </a>
        <AppNav :current_page="route.name" />
    </header>
</template>

<style scoped>
header {
    display: flex;
    gap: 2rem;
}

img {
    width: 100%;
    min-width: 100px;
    max-width: 200px;
    height: auto;
}
</style>
