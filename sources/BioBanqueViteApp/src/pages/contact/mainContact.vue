<script setup>
import { ref } from 'vue';

const api_url = import.meta.env.VITE_API_URL

const form = ref({})
const resp_text = ref(null)
const resp_class = ref(null)

async function formSubmit() {
    try {
        resp_class.value = "normal"
        resp_text.value = "Envoi en cours…"

        const resp = await fetch(api_url + '/contact', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            },
            body: JSON.stringify(form.value)
        })

        if (resp.ok) {
            form.value = {}
            resp_class.value = "succes"
            resp_text.value = 'Le mail a été envoyé'
        }
        else {
            resp_class.value = "failed"
            resp_text.value = "Erreur pendant l'envoi du mail"
        }
    }
    catch (error) {
        resp_class.value = "failed"
        resp_text.value = "Erreur pendant l'envoi du mail"
        console.log(error);
    }
}

</script>

<template>
    <div id="main-content">
        <section id="form-section">
            <h2>Formulaire de contact</h2>
            <form method="POST" @submit.prevent="formSubmit">
                <label for="nom_prenom" class="required">Nom / Prénom</label>
                <input type="text" v-model="form.nom_prenom" name="nom_prenom" required maxlength="50">

                <label for="email" class="required">Email professionel</label>
                <input type="email" v-model="form.email" name="email" required maxlength="50">

                <label for="objet" class="required">Objet</label>
                <input type="text" v-model="form.objet" name="objet" required maxlength="100">

                <label for="message" class="required">Message</label>
                <textarea v-model="form.message" name="message" required maxlength="300"></textarea>


                <button type="submit">Envoyer</button>
                <span id="resp" :class="resp_class">{{ resp_text }}</span>
            </form>
        </section>
    </div>
</template>

<style scoped>
section {
    border: solid 1px #e4e5ea;
    background-color: #f9f9f9;
}

h2 {
    margin: auto auto 0.5rem auto;
}

input,
textarea {
    width: 100%;
    margin: 0.5rem 0;
    box-sizing: border-box;
    padding: 0.5rem;
    background-color: #eaeaea;
    border-radius: 4px;
    border: 1px solid #ccc;
}

textarea {
    min-height: 10lh;
    max-height: min(20lh, 20vh);
    field-sizing: content;
    resize: none;
}

.required::after {
    content: ' *';
    color: red;
}

.succes {
    color: white;
    background-color: #057e05;
}

.failed {
    color: white;
    background-color: #960707;
}

.normal {
    color: unset;
    background-color: unset;
}

#form-section {
    padding: 1rem;
}

#resp {
    margin-left: 1rem;
    padding: 4px;
    border-radius: 4px;
}
</style>