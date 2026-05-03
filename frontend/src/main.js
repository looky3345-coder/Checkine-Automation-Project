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
    clientId : '394310842802-rd3srp5h3dk2jrfs828neshopkqd145a.apps.googleusercontent.com',
})
app.mount('#app')