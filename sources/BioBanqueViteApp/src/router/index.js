import { createRouter, createWebHistory } from 'vue-router'
import mainCatalogue from '@/pages/catalogue/mainCatalogue.vue'
import mainMaladie from '@/pages/maladie/mainMaladie.vue'
import mainContact from '@/pages/contact/mainContact.vue'
import mainDemande from '@/pages/demande/mainDemande.vue'
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: { name: 'catalogue' }
    },
    {
      path: '/catalogue',
      name: 'catalogue',
      component: mainCatalogue,
    },
    {
      path: '/maladie/:maladie_libelle(.*)',
      name: 'maladie',
      component: mainMaladie,
    },
    {
      path: '/contact',
      name: 'contact',
      component: mainContact,
    },
    {
      path: '/demande',
      name: 'demande',
      component: mainDemande,
    },
  ],
})

export default router
