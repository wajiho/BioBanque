<script setup>
import TomSelect from 'tom-select';
import { onActivated, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { type_color } from '@/stores/types';

const api_url = import.meta.env.VITE_API_URL
const route = useRoute()
const current_date = ref(new Date().toISOString().split("T")[0])
const resp_text = ref(null)
const resp_class = ref(null)
const selected_maladies = ref([])

async function formSubmit() {
    try {
        const form = document.querySelector("#form-demande")
        resp_class.value = "normal"
        resp_text.value = "Envoi en cours…"

        const form_data = new FormData(form)

        const resp = await fetch(api_url + '/demande', {
            method: 'POST',
            body: form_data
        })

        if (resp.ok) {
            form.reset()
            resp_class.value = "succes"
            resp_text.value = 'La demande a été envoyé'
            // Réinitialise les select
            document.querySelectorAll('.tom-select').forEach(s => { s.tomselect?.clear(); })
        }
        else if (resp.status === 400) {
            const message = await resp.json()
            resp_class.value = "failed"
            resp_text.value = message.detail
        }

        else {
            resp_class.value = "failed"
            resp_text.value = "Erreur pendant l'envoi de la demande"
        }
    }
    catch (error) {
        resp_class.value = "failed"
        resp_text.value = "Erreur pendant l'envoi de la demande"
        console.log(error);
    }
}


onMounted(async () => {
    // Init Tom-select
    const select_components = document.querySelectorAll(".tom-select")
    select_components.forEach(s => {
        const basic_config = {
            maxOptions: null,
            plugins: { clear_button: { title: '' }, input_autogrow: {} },
            clearAfterSelect: true,
            refreshThrottle: 100,

        }
        if (s.multiple) {
            basic_config.plugins.remove_button = { title: '' }
            basic_config.maxItems = 20
        } new TomSelect(s, basic_config)
    });

    // Appel API
    try {
        const resp = await fetch(api_url + "/maladie_simple")
        const data = await resp.json()

        document.querySelector("#maladies").tomselect.addOptions(data.map((e) => ({ value: e, text: e })))

    } catch (error) {
        console.log(error)
    }

    // Si on clique sur Demander un devis de la page Maladie
    if (route.query.maladie_libelle) {
        document.querySelector("#maladies").tomselect.addItem(route.query.maladie_libelle)
    }
})

// Vérification si l'utilisateur ne dépasse pas la limite des maladies.
// Si il ajoute des maladies avec l'interface vueMaladie, il ne pourrait pas remarquer que les maladies ne sont pas ajoutées à la liste
watch(selected_maladies, (new_selected_maladies) => {
    const ts = document.querySelector("#maladies").tomselect
    const style = document.querySelector("#max-maladies").style
    if (new_selected_maladies.length == ts.settings.maxItems) {
        style.display = "contents"
    }
    else {
        style.display = "none"
    }
})

onBeforeUnmount(() => {
    // Destruction des instances Tom-select
    document.querySelectorAll(".tom-select").forEach(s => {
        if (s.tomselect) {
            s.tomselect.destroy();
        }
    });
})

onActivated(() => {
    // Si on clique sur Demander un devis de la page Maladie
    // On utilise onActivated, car on utilise KeepAlive dans App.vue.
    if (route.query.maladie_libelle) {
        document.querySelector("#maladies").tomselect.addItem(route.query.maladie_libelle)
    }
})

</script>


<template>
    <form method="POST" @submit.prevent="formSubmit" id="form-demande">
        <label for="nom_prenom" class="required">Nom / Prénom</label>
        <input type="text" name="nom_prenom" required maxlength="50">

        <label for="etablissement" class="required">Établissement / Service</label>
        <input type="text" name="etablissement" required maxlength="50">

        <label for="email" class="required">Email professionel</label>
        <input type="email" name="email" required maxlength="50">

        <label for="telephone">Numéro de téléphone</label>
        <input type="tel" name="telephone" maxlength="50">

        <label for="maladies" class="required">Maladies <span id="max-maladies">Vous avez atteind le maximum de
                maladies</span></label>
        <select name="maladies" class="tom-select" v-model="selected_maladies" id="maladies" multiple required>
        </select>

        <label for="types" class="required">Types d'échantillons</label>
        <select name="types" class="tom-select" id="types" multiple required>
            <option v-for="t in Object.keys(type_color)" :value="t">{{ t }}</option>
        </select>

        <label for="nombre_patients" class="required">Nombre de patients</label>
        <input type="text" name="nombre_patients" required maxlength="200">

        <label for="nombre_echantillons" class="required">Nombre d'échantillons</label>
        <input type="text" name="nombre_echantillons" required maxlength="200">

        <label for="quantite" class="required">Quantité</label>
        <input type="text" name="quantite" required maxlength="200">

        <label for="projet" class="required">Titre du projet de recherche (fournir un résumé du projet)</label>
        <textarea name="projet" required maxlength="2000"></textarea>

        <label for="echeance" class="required">Échéance souhaitée</label>
        <input type="date" name="echeance" :min="current_date" required>

        <label for="files">Références protocoles / documents (maximum 10MB, pdf et images)</label>
        <input type="file" name="files" multiple accept=".pdf,image/*" maxlength="10">

        <div id="response_wrapper"> <button type="submit">Envoyer la demande</button>
            <span id="resp" :class="resp_class">{{ resp_text }}</span>
        </div>

    </form>
</template>

<style scoped>
button {
    margin: 0.5rem 0;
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

input[type="file"] {
    border: unset;
    background-color: unset;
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

#resp {
    margin-left: 1rem;
    padding: 4px;
    border-radius: 4px;
}

#response_wrapper {
    display: flex;
    align-items: center;
}

#max-maladies {
    color: red;
    display: none;
}

/* Pour affecter les classes tom-select */
:deep(.ts-control) {
    background-color: #eaeaea !important;
    margin: 0.5rem 0;
}
</style>