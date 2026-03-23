import { createI18n } from "vue-i18n";
import en from "./locales/en.json";
import ar from "./locales/ar.json";
import tr from "./locales/tr.json";
import fr from "./locales/fr.json";

function detectDefaultLocale() {
  const saved = localStorage.getItem("maslak_portal_locale");
  if (saved) return saved;
  const lang = (navigator.language || "").toLowerCase();
  if (lang.startsWith("ar")) return "ar";
  if (lang.startsWith("tr")) return "tr";
  if (lang.startsWith("fr")) return "fr";
  return "en";
}

const savedLocale = detectDefaultLocale();

const i18n = createI18n({
  legacy: false,
  locale: savedLocale,
  fallbackLocale: "en",
  messages: { en, ar, tr, fr },
});

if (savedLocale === "ar") {
  document.documentElement.dir = "rtl";
  document.documentElement.lang = "ar";
} else {
  document.documentElement.dir = "ltr";
  document.documentElement.lang = savedLocale;
}

export function setLocale(locale) {
  i18n.global.locale.value = locale;
  localStorage.setItem("maslak_portal_locale", locale);
  document.documentElement.dir = locale === "ar" ? "rtl" : "ltr";
  document.documentElement.lang = locale;
}

export const SUPPORTED_LOCALES = [
  { code: "en", label: "English", flag: "EN" },
  { code: "ar", label: "العربية", flag: "AR" },
  { code: "tr", label: "Türkçe", flag: "TR" },
  { code: "fr", label: "Français", flag: "FR" },
];

export default i18n;
