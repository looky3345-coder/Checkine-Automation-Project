import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { createPinia } from 'pinia'
import GoogleSignInPlugin from 'vue3-google-signin'
import './assets/main.css'
const app = createApp(App)
const pinia = createPinia()

app.use(router) 
app.use(pinia)
app.use(GoogleSignInPlugin, {
    clientId : '91256644302-918us2v875845e8gtrege2j4iqo1fsmo.apps.googleusercontent.com',
})
app.mount('#app')