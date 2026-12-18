<script setup></script>
<template>
    <footer>
        <img src="/images/logo_hcl.svg" alt="Logo des HCL">
        <div id="legal">
            <span>© 2024 Hospices Civils de Lyon</span>
            <a href="https://recherche.chu-lyon.fr/mentions-legales">Mentions légales |</a>
            <a href="https://recherche.chu-lyon.fr/accessibilite">Accessibilité : partiellement conforme</a>
        </div>
        <div id="adress">
            <span>Hospices Civils de Lyon</span>
            <span>3 Quai des Célestins</span>
            <span>69002 Lyon</span>
        </div>
    </footer>
</template>
<style scoped>
footer {
    background-color: #1a272b;
    padding: 35px 0 36px 0;
    display: flex;
    justify-content: space-around;
    align-items: center;
}

img {
    height: 130px;
}

a,
span {
    color: white;

}

a {
    text-decoration: none;
    font-size: 18px;
}

#adress {
    display: flex;
    flex-direction: column;
}

#adress>span {
    font-size: 17px;
    line-height: 1.5rem;
}

#legal {
    display: flex;
    flex-direction: column;
    text-align: center;
}

#legal>* {
    font-size: 14px;
    font-style: italic;
    line-height: 1.5rem;
}

@media screen and (max-width: 1000px) {
    footer {
        flex-direction: column;
        gap: 3rem;
    }

}
</style>