<script setup>
import formDemande from './formDemande.vue';
</script>

<template>
    <div id="main-content">
        <section id="form-section">
            <h2>Formulaire de demande / devis</h2>
            <formDemande />
        </section>

        <section id="informations-section">
            <h2>Informations utiles</h2>
            <ul>
                <li>Délai indicatif : 2-4 semaines</li>
                <li>Conditions : conformité protocole & éthique</li>
                <li>Documents requis : protocole, CPP si applicable</li>
                <li>Contrat/bon de commande nécessaire</li>
            </ul>
        </section>

        <section id="contact-section">
            <h2>Contact administratif</h2>
            <p>CRB HCL : crb@chu-lyon.fr</p>
            <a href="https://www.chu-lyon.fr/sites/default/files/Plaquette%20de%20pr%C3%A9sentation%20CRB%202026.pdf"
                target="_blanc">Plaquette du CRB</a>
        </section>
    </div>

</template>

<style scoped>
section {
    border: solid 1px #e4e5ea;
    padding: 1rem;
    background-color: #f9f9f9;
}

h2 {
    margin: auto auto 0.5rem auto;
}

ul {
    line-height: 2rem;
}

a {
    font-size: 18px;
}

#main-content {
    display: grid;
    grid-template-columns: auto auto;
    grid-template-rows: auto auto;
    gap: 1rem;
}

#form-section {
    grid-row: span 2;
}

@media screen and (max-width: 1000px) {
    #main-content {
        display: flex;
        flex-direction: column;
    }
}
</style>