<script setup>

const props = defineProps({
    current_page: String,
})

const menu_items = [
    { text: 'Catalogue', name: 'catalogue' },
    { text: 'Demandes / Devis', name: 'demande' },
    { text: 'Contact', name: 'contact' },
]

</script>

<template>
    <nav>
        <RouterLink v-for="item in menu_items" :key="item.name" :id="item.name"
            :class="['router-link', { 'current': (current_page === item.name) }]" :to="{ name: item.name }">
            {{ item.text }}
        </RouterLink>
    </nav>
</template>

<style scoped>
nav {
    font-weight: bold;
    font-family: "FuturaStdHeavy", sans-serif;
    display: flex;
    justify-content: center;
    align-items: center;
    text-align: center;
}

.router-link {
    font-size: large;
    padding: 15px;
}

.router-link.current {
    color: black;
}

#demande {
    border-right: 2px solid var(--primary-color);
    border-left: 2px solid var(--primary-color);
}

@media screen and (max-width: 1000px) {
    .router-link {
        padding: 7px;
        font-size: medium;
    }
}

@media screen and (max-width: 450px) {
    .router-link {
        font-size: small;
    }

}
</style>