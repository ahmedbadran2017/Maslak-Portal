import { createApp } from "vue";
import { FrappeUI, setConfig, frappeRequest } from "frappe-ui";
import App from "./App.vue";
import router from "./router";
import i18n from "./i18n";
import "./index.css";

setConfig("resourceFetcher", frappeRequest);

const app = createApp(App);

app.config.errorHandler = (err, vm, info) => {
  console.error(`[Maslak Portal Error] ${info}:`, err);
};

app.use(FrappeUI);
app.use(i18n);
app.use(router);
app.mount("#app");
