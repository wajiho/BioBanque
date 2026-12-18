<script setup>
import AppHeader from './AppHeader.vue';
import AppFooter from './AppFooter.vue';
import { useRoute } from 'vue-router';


const route = useRoute()
// Nom des Composants qui restent en cache, correspond au nom du composant ou si non définit au nom du fichier
const cachedComponents = ["mainCatalogue", "mainContact", "mainDemande"]

</script>

<template>
  <AppHeader />
  <main>
    <RouterView v-slot="{ Component }">
      <KeepAlive :include="cachedComponents">
        <component :is="Component" />
      </KeepAlive>
    </RouterView>
  </main>
  <AppFooter />
</template>

<style>
@import './main.css'
</style>